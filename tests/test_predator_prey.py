import math
import time
from collections.abc import Callable

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from axiom.envs import (
    BudgetExceeded,
    HollingII,
    HollingIII,
    InvalidExperiment,
    LotkaVolterra,
    PredatorPrey,
    PredatorPreyExperiment,
    PredatorPreyLaw,
    log_trajectories,
    predator_prey_trajectory,
)

BIG = 1_000_000.0
LV = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
H2 = HollingII(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4)
H3 = HollingIII(
    prey_growth=1.0, predation=0.002, conversion=0.001, predator_death=0.5, handling=0.4
)

valid_times = st.lists(
    st.floats(min_value=0.05, max_value=20.0), min_size=1, max_size=20, unique=True
).map(lambda ts: tuple(sorted(ts)))
start = st.floats(min_value=1.0, max_value=200.0)


def make(
    law: PredatorPreyLaw = LV, noise: float = 0.0, budget: float = BIG, seed: int = 0
) -> PredatorPrey:
    return PredatorPrey(law=law, noise_std=noise, budget=budget, seed=seed)


@pytest.mark.parametrize(
    ("prey0", "predator0", "times"),
    [
        (1.0, 1.0, (20.0,)),
        (200.0, 200.0, (1e-9,)),
        (30.0, 10.0, tuple(0.4 * (i + 1) for i in range(50))),
    ],
)
def test_inclusive_boundaries_are_accepted(
    prey0: float, predator0: float, times: tuple[float, ...]
) -> None:
    obs = make(H2).run(PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times))
    assert len(obs.prey) == len(obs.predator) == len(times)


@pytest.mark.parametrize("bad", [math.inf, -math.inf, 0.0, -3.0, 200.5])
def test_out_of_range_or_non_finite_starts_are_refused(bad: float) -> None:
    for prey0, predator0 in ((bad, 10.0), (10.0, bad)):
        with pytest.raises(InvalidExperiment):
            make().run(PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=(1.0,)))


def test_exactly_affordable_experiment_is_accepted_then_nothing_fits() -> None:
    env = make(budget=1.3)
    env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(1.0, 2.0, 3.0)))
    assert env.remaining_budget == pytest.approx(0.0, abs=1e-9)
    with pytest.raises(BudgetExceeded):
        env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(1.0,)))


def test_each_measurement_time_is_charged_once_for_both_species() -> None:
    env = make(H3, budget=10.0)
    obs = env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(1.0, 2.0, 3.0, 4.0)))
    assert obs.cost == pytest.approx(1.4)
    assert env.remaining_budget == pytest.approx(8.6)


@pytest.mark.parametrize(
    "build",
    [
        lambda: PredatorPrey(law=LV, noise_std=-0.1, budget=1.0, seed=0),
        lambda: PredatorPrey(law=LV, noise_std=math.nan, budget=1.0, seed=0),
        lambda: PredatorPrey(law=LV, noise_std=0.1, budget=-1.0, seed=0),
        lambda: PredatorPrey(law=LV, noise_std=0.1, budget=math.inf, seed=0),
    ],
)
def test_invalid_construction_is_rejected(build: Callable[[], PredatorPrey]) -> None:
    with pytest.raises(ValueError, match=r"."):
        build()


@given(prey0=start, predator0=start, times=valid_times)
@settings(max_examples=30, deadline=None)
def test_refused_experiments_change_neither_budget_nor_noise_stream(
    prey0: float, predator0: float, times: tuple[float, ...]
) -> None:
    probed = make(H2, noise=0.2, budget=50.0, seed=5)
    control = make(H2, noise=0.2, budget=50.0, seed=5)
    with pytest.raises(InvalidExperiment):
        probed.run(PredatorPreyExperiment(prey0=0.0, predator0=predator0, times=times))
    with pytest.raises(BudgetExceeded):
        make(H2, noise=0.2, budget=0.5).run(
            PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times)
        )
    assert probed.remaining_budget == 50.0
    experiment = PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times)
    assert probed.run(experiment) == control.run(experiment)


@given(prey0=start, predator0=start, times=valid_times)
@settings(max_examples=30, deadline=None)
def test_lotka_volterra_conserves_its_first_integral(
    prey0: float, predator0: float, times: tuple[float, ...]
) -> None:
    obs = make(LV).run(PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times))

    def invariant(x: float, y: float) -> float:
        return 0.02 * x - 0.8 * math.log(x) + 0.05 * y - math.log(y)

    scale = abs(invariant(prey0, predator0)) + 1.0
    for x, y in zip(obs.prey, obs.predator, strict=True):
        assert abs(invariant(x, y) - invariant(prey0, predator0)) < 1e-6 * scale


@given(prey0=start, predator0=start, times=valid_times)
@settings(max_examples=30, deadline=None)
def test_observations_are_positive_and_finite_and_prefix_consistent(
    prey0: float, predator0: float, times: tuple[float, ...]
) -> None:
    for law in (LV, H2, H3):
        full = make(law).run(PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times))
        head = make(law).run(
            PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=times[:1])
        )
        values = np.array(full.prey + full.predator)
        assert np.all(np.isfinite(values))
        assert np.all(values > 0)
        assert head.prey[0] == pytest.approx(full.prey[0], rel=1e-8)
        assert head.predator[0] == pytest.approx(full.predator[0], rel=1e-8)


def test_a_full_horizon_experiment_is_fast() -> None:
    env = make(H2)
    began = time.perf_counter()
    env.run(PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(2.0, 6.0, 10.0, 20.0)))
    assert time.perf_counter() - began < 1.0


@pytest.mark.parametrize(
    ("kind", "params"),
    [
        (LotkaVolterra, [(1.0, 0.05, 0.02, 0.8), (0.7, 0.03, 0.04, 0.4)]),
        (HollingII, [(1.0, 0.05, 0.02, 0.5, 0.4), (1.3, 0.04, 0.03, 0.9, 2.0)]),
        (HollingIII, [(1.0, 0.002, 0.001, 0.5, 0.4), (1.2, 0.003, 0.002, 0.7, 1.0)]),
    ],
)
def test_batched_log_trajectories_agree_with_one_at_a_time(
    kind: type[PredatorPreyLaw], params: list[tuple[float, ...]]
) -> None:
    times = (1.0, 3.0, 7.5)
    initial = np.array([[30.0, 10.0], [10.0, 30.0], [60.0, 5.0]])
    batch = log_trajectories(kind, np.array(params), initial, times)
    assert batch.shape == (2, 3, 3, 2)
    for i, p in enumerate(params):
        for j, (prey0, predator0) in enumerate(initial):
            prey, predator = predator_prey_trajectory(kind(*p), prey0, predator0, times)
            assert np.exp(batch[i, j, :, 0]) == pytest.approx(prey, rel=1e-9, abs=0.0)
            assert np.exp(batch[i, j, :, 1]) == pytest.approx(predator, rel=1e-9, abs=0.0)


def test_lotka_volterra_and_holling_ii_equilibria_remain_constant() -> None:
    times = (1.0, 5.0, 12.0, 20.0)
    lv_obs = make(LV).run(PredatorPreyExperiment(prey0=40.0, predator0=20.0, times=times))
    assert lv_obs.prey == pytest.approx((40.0,) * 4, rel=1e-9)
    assert lv_obs.predator == pytest.approx((20.0,) * 4, rel=1e-9)

    h2_prey = H2.predator_death / (H2.conversion - H2.predator_death * H2.predation * H2.handling)
    h2_pred = H2.prey_growth * (1.0 + H2.predation * H2.handling * h2_prey) / H2.predation
    h2_obs = make(H2).run(PredatorPreyExperiment(prey0=h2_prey, predator0=h2_pred, times=times))
    assert h2_obs.prey == pytest.approx((h2_prey,) * 4, rel=1e-9)
    assert h2_obs.predator == pytest.approx((h2_pred,) * 4, rel=1e-9)


@pytest.mark.parametrize(
    ("build", "field"),
    [
        (lambda: LotkaVolterra(0.0, 0.05, 0.02, 0.8), "prey_growth"),
        (lambda: LotkaVolterra(1.0, -0.05, 0.02, 0.8), "predation"),
        (lambda: LotkaVolterra(1.0, 0.05, math.nan, 0.8), "conversion"),
        (lambda: LotkaVolterra(1.0, 0.05, 0.02, 0.0), "predator_death"),
        (lambda: HollingII(1.0, 0.05, 0.02, 0.5, 0.0), "handling"),
        (lambda: HollingIII(1.0, 0.002, 0.001, 0.5, math.inf), "handling"),
    ],
)
def test_invalid_predator_prey_law_parameters_name_offending_field(
    build: Callable[[], object], field: str
) -> None:
    with pytest.raises(ValueError, match=field):
        build()


@pytest.mark.parametrize(
    "times",
    [
        (),
        (0.0,),
        (1.0, 1.0),
        (4.0, 2.0),
        (20.1,),
        tuple(0.3 * (i + 1) for i in range(51)),
    ],
)
def test_invalid_predator_prey_times_are_refused_without_charge(times: tuple[float, ...]) -> None:
    env = make(H2, budget=5.0)
    with pytest.raises(InvalidExperiment):
        env.run(PredatorPreyExperiment(prey0=20.0, predator0=10.0, times=times))
    assert env.remaining_budget == 5.0


def test_invalid_predator_prey_experiment_takes_precedence_over_zero_budget() -> None:
    env = make(LV, budget=0.0)
    with pytest.raises(InvalidExperiment):
        env.run(PredatorPreyExperiment(prey0=0.5, predator0=10.0, times=(1.0,)))


def test_seeded_predator_prey_noise_is_reproducible_and_distinct_per_seed() -> None:
    exp = PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=(1.0, 3.0, 5.0))
    first = make(H3, noise=0.2, seed=4).run(exp)
    repeat = make(H3, noise=0.2, seed=4).run(exp)
    other = make(H3, noise=0.2, seed=5).run(exp)
    assert first == repeat
    assert first.prey != other.prey
    assert first.predator != other.predator
