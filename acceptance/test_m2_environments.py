import math
import statistics
from collections.abc import Callable

import pytest

from axiom.envs import (
    BudgetExceeded,
    Gompertz,
    GrowthExperiment,
    HollingII,
    HollingIII,
    InvalidExperiment,
    Law,
    Logistic,
    LotkaVolterra,
    PopulationGrowth,
    PredatorPrey,
    PredatorPreyExperiment,
    Richards,
)

pytestmark = pytest.mark.xfail(strict=True, reason="pending: Milestone 2")

BIG_BUDGET = 1_000_000.0
REL = 1e-6


def growth_values(
    law: Logistic | Gompertz | Richards, n0: float, times: tuple[float, ...]
) -> tuple[float, ...]:
    env = PopulationGrowth(law=law, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    return env.run(GrowthExperiment(n0=n0, times=times)).values


def test_logistic_noise_free_matches_closed_form() -> None:
    law = Logistic(rate=1.0, capacity=100.0)
    values = growth_values(law, 10.0, (1.0, 3.0, math.log(9.0)))
    assert values == pytest.approx((23.19693166840739, 69.05678577030156, 50.0), rel=REL)
    assert growth_values(law, 300.0, (2.0,)) == pytest.approx((109.91710869154667,), rel=REL)


def test_gompertz_noise_free_matches_closed_form() -> None:
    law = Gompertz(rate=0.5, capacity=100.0)
    values = growth_values(law, 10.0, (1.0, 4.0))
    assert values == pytest.approx((24.743967711752855, 73.22589976046449), rel=REL)
    assert growth_values(law, 300.0, (2.0,)) == pytest.approx((149.80389331128933,), rel=REL)


def test_richards_matches_closed_form_and_reduces_to_logistic() -> None:
    values = growth_values(Richards(rate=1.0, capacity=100.0, shape=3.0), 10.0, (1.0, 4.0))
    assert values == pytest.approx((13.948139877153698, 37.282152285459034), rel=REL)
    times = (1.0, 2.0, 5.0, 10.0)
    richards = growth_values(Richards(rate=0.7, capacity=120.0, shape=1.0), 5.0, times)
    logistic = growth_values(Logistic(rate=0.7, capacity=120.0), 5.0, times)
    assert richards == pytest.approx(logistic, rel=REL)


def test_lotka_volterra_matches_reference_and_conserves_invariant() -> None:
    law = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
    env = PredatorPrey(law=law, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    obs = env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(2.0, 5.0)))
    assert obs.prey == pytest.approx((75.00332677378654, 18.000957848735023), rel=REL)
    assert obs.predator == pytest.approx((15.76807364839971, 24.760756146554986), rel=REL)

    def first_integral(x: float, y: float) -> float:
        return 0.02 * x - 0.8 * math.log(x) + 0.05 * y - 1.0 * math.log(y)

    times = tuple(float(t) for t in range(1, 21))
    trajectory = env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=times))
    start = first_integral(30.0, 10.0)
    for x, y in zip(trajectory.prey, trajectory.predator, strict=True):
        assert first_integral(x, y) == pytest.approx(start, rel=REL)


@pytest.mark.parametrize(
    ("law", "prey", "predator"),
    [
        (
            HollingII(
                prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4
            ),
            (143.18011443000293, 2240.2521898623945),
            (11.217964138745781, 36.900216047164164),
        ),
        (
            HollingIII(
                prey_growth=1.0, predation=0.002, conversion=0.001, predator_death=0.5, handling=0.4
            ),
            (99.69963181890148, 103.08172418786339),
            (20.859549065653074, 164.21874572498754),
        ),
    ],
)
def test_holling_noise_free_matches_reference(
    law: HollingII | HollingIII, prey: tuple[float, float], predator: tuple[float, float]
) -> None:
    env = PredatorPrey(law=law, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    obs = env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(2.0, 5.0)))
    assert obs.prey == pytest.approx(prey, rel=REL)
    assert obs.predator == pytest.approx(predator, rel=REL)


EQUILIBRIUM_TIMES = (1.0, 5.0, 20.0)


@pytest.mark.parametrize(
    ("law", "start"),
    [
        (Logistic(rate=0.9, capacity=80.0), (80.0,)),
        (Gompertz(rate=0.9, capacity=80.0), (80.0,)),
        (
            LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8),
            (40.0, 20.0),
        ),
        (
            HollingII(
                prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4
            ),
            (50.0, 40.0),
        ),
    ],
)
def test_equilibrium_starts_stay_constant(law: Law, start: tuple[float, ...]) -> None:
    if isinstance(law, Logistic | Gompertz):
        values = growth_values(law, start[0], EQUILIBRIUM_TIMES)
        assert values == pytest.approx((start[0],) * 3, rel=REL)
        return
    assert isinstance(law, LotkaVolterra | HollingII)
    env = PredatorPrey(law=law, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    obs = env.run(
        PredatorPreyExperiment(prey0=start[0], predator0=start[1], times=EQUILIBRIUM_TIMES)
    )
    assert obs.prey == pytest.approx((start[0],) * 3, rel=REL)
    assert obs.predator == pytest.approx((start[1],) * 3, rel=REL)


def assert_log_noise(clean: list[float], noisy: list[float], noise_std: float) -> None:
    errors = [math.log(m / t) for m, t in zip(noisy, clean, strict=True)]
    assert len(errors) == 1000
    assert abs(statistics.fmean(errors)) < 0.01
    assert 0.9 * noise_std < statistics.stdev(errors) < 1.1 * noise_std


def test_lognormal_noise_is_unbiased_with_configured_scale() -> None:
    times = tuple(0.4 * (i + 1) for i in range(50))
    law = Logistic(rate=0.5, capacity=100.0)
    clean_growth = PopulationGrowth(law=law, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    noisy_growth = PopulationGrowth(law=law, noise_std=0.1, budget=BIG_BUDGET, seed=11)
    clean: list[float] = []
    noisy: list[float] = []
    for i in range(20):
        experiment = GrowthExperiment(n0=1.0 + 10.0 * i, times=times)
        clean.extend(clean_growth.run(experiment).values)
        noisy.extend(noisy_growth.run(experiment).values)
    assert_log_noise(clean, noisy, 0.1)

    lv = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
    clean_pp = PredatorPrey(law=lv, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    noisy_pp = PredatorPrey(law=lv, noise_std=0.1, budget=BIG_BUDGET, seed=12)
    clean = []
    noisy = []
    for i in range(10):
        pp_experiment = PredatorPreyExperiment(prey0=20.0 + 5.0 * i, predator0=10.0, times=times)
        truth = clean_pp.run(pp_experiment)
        measured = noisy_pp.run(pp_experiment)
        clean.extend(truth.prey + truth.predator)
        noisy.extend(measured.prey + measured.predator)
    assert_log_noise(clean, noisy, 0.1)


def test_cost_and_over_budget_refusal() -> None:
    growth = PopulationGrowth(
        law=Logistic(rate=1.0, capacity=100.0), noise_std=0.0, budget=10.0, seed=0
    )
    obs = growth.run(GrowthExperiment(n0=10.0, times=(1.0, 2.0, 3.0)))
    assert obs.cost == pytest.approx(1.3)
    assert len(obs.values) == 3
    assert growth.remaining_budget == pytest.approx(8.7)

    lv = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
    pp = PredatorPrey(law=lv, noise_std=0.0, budget=2.0, seed=0)
    first = pp.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(1.0, 2.0)))
    assert first.cost == pytest.approx(1.2)
    assert len(first.prey) == len(first.predator) == 2
    with pytest.raises(BudgetExceeded):
        pp.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(1.0,)))
    assert pp.remaining_budget == pytest.approx(0.8)


TOO_MANY_TIMES = tuple(0.1 * (i + 1) for i in range(51))
BAD_TIMES = [(), (2.0, 1.0), (1.0, 1.0), (0.0,), (20.5,), TOO_MANY_TIMES]


@pytest.mark.parametrize(
    ("n0", "times"),
    [(0.5, (1.0,)), (1000.5, (1.0,)), (math.nan, (1.0,))] + [(10.0, t) for t in BAD_TIMES],
)
def test_invalid_growth_experiments_refused(n0: float, times: tuple[float, ...]) -> None:
    env = PopulationGrowth(
        law=Logistic(rate=1.0, capacity=100.0), noise_std=0.0, budget=10.0, seed=0
    )
    with pytest.raises(InvalidExperiment):
        env.run(GrowthExperiment(n0=n0, times=times))
    assert env.remaining_budget == pytest.approx(10.0)


@pytest.mark.parametrize(
    ("prey0", "predator0", "times"),
    [(0.5, 10.0, (1.0,)), (10.0, 200.5, (1.0,)), (math.nan, 10.0, (1.0,))]
    + [(10.0, 10.0, t) for t in BAD_TIMES],
)
def test_invalid_predator_prey_experiments_refused(
    prey0: float, predator0: float, times: tuple[float, ...]
) -> None:
    law = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
    env = PredatorPrey(law=law, noise_std=0.0, budget=10.0, seed=0)
    with pytest.raises(InvalidExperiment):
        env.run(PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times))
    assert env.remaining_budget == pytest.approx(10.0)


@pytest.mark.parametrize(
    "make",
    [
        lambda: Logistic(rate=0.0, capacity=100.0),
        lambda: Logistic(rate=1.0, capacity=-5.0),
        lambda: Logistic(rate=math.inf, capacity=100.0),
        lambda: Gompertz(rate=1.0, capacity=0.0),
        lambda: Richards(rate=1.0, capacity=100.0, shape=0.0),
        lambda: LotkaVolterra(prey_growth=1.0, predation=0.0, conversion=0.02, predator_death=0.8),
        lambda: HollingII(
            prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=-1.0
        ),
        lambda: HollingIII(
            prey_growth=math.nan,
            predation=0.002,
            conversion=0.001,
            predator_death=0.5,
            handling=0.4,
        ),
    ],
)
def test_invalid_law_parameters_rejected(make: Callable[[], Law]) -> None:
    with pytest.raises(ValueError, match=r"."):
        make()


def test_same_seed_reproduces_and_different_seed_differs() -> None:
    growth_experiments = [
        GrowthExperiment(n0=5.0 + 20.0 * i, times=(0.5, 1.5, 3.0)) for i in range(5)
    ]
    pp_experiments = [
        PredatorPreyExperiment(prey0=20.0 + 5.0 * i, predator0=10.0, times=(0.5, 1.5, 3.0))
        for i in range(5)
    ]

    def run_growth(seed: int) -> list[tuple[float, ...]]:
        env = PopulationGrowth(
            law=Gompertz(rate=0.6, capacity=150.0), noise_std=0.1, budget=100.0, seed=seed
        )
        return [env.run(e).values for e in growth_experiments]

    def run_pp(seed: int) -> list[tuple[tuple[float, ...], tuple[float, ...]]]:
        law = HollingII(
            prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4
        )
        env = PredatorPrey(law=law, noise_std=0.1, budget=100.0, seed=seed)
        return [(o.prey, o.predator) for o in (env.run(e) for e in pp_experiments)]

    assert run_growth(42) == run_growth(42)
    assert run_growth(42) != run_growth(43)
    assert run_pp(42) == run_pp(42)
    assert run_pp(42) != run_pp(43)
