import math
from collections.abc import Callable

import pytest
from hypothesis import given
from hypothesis import strategies as st

from axiom.envs import (
    BudgetExceeded,
    Gompertz,
    GrowthExperiment,
    InvalidExperiment,
    Logistic,
    PopulationGrowth,
    Richards,
)

BIG = 1_000_000.0
LAW = Logistic(rate=0.8, capacity=200.0)

valid_times = st.lists(
    st.floats(min_value=0.01, max_value=20.0), min_size=1, max_size=50, unique=True
).map(lambda ts: tuple(sorted(ts)))


def make(noise: float = 0.0, budget: float = BIG, seed: int = 0) -> PopulationGrowth:
    return PopulationGrowth(law=LAW, noise_std=noise, budget=budget, seed=seed)


@pytest.mark.parametrize(
    ("n0", "times"),
    [(1.0, (20.0,)), (1000.0, (1e-9,)), (10.0, tuple(0.4 * (i + 1) for i in range(50)))],
)
def test_inclusive_boundaries_are_accepted(n0: float, times: tuple[float, ...]) -> None:
    assert len(make().run(GrowthExperiment(n0=n0, times=times)).values) == len(times)


@pytest.mark.parametrize("n0", [math.inf, -math.inf, 0.0, -3.0])
def test_non_finite_or_out_of_range_start_is_refused(n0: float) -> None:
    with pytest.raises(InvalidExperiment):
        make().run(GrowthExperiment(n0=n0, times=(1.0,)))


@pytest.mark.parametrize("times", [(math.nan,), (math.inf,), (1.0, math.nan)])
def test_non_finite_times_are_refused(times: tuple[float, ...]) -> None:
    with pytest.raises(InvalidExperiment):
        make().run(GrowthExperiment(n0=10.0, times=times))


def test_exactly_affordable_experiment_is_accepted_then_nothing_fits() -> None:
    env = make(budget=1.3)
    env.run(GrowthExperiment(n0=10.0, times=(1.0, 2.0, 3.0)))
    assert env.remaining_budget == pytest.approx(0.0, abs=1e-9)
    with pytest.raises(BudgetExceeded):
        env.run(GrowthExperiment(n0=10.0, times=(1.0,)))


@pytest.mark.parametrize(
    "build",
    [
        lambda: PopulationGrowth(law=LAW, noise_std=-0.1, budget=1.0, seed=0),
        lambda: PopulationGrowth(law=LAW, noise_std=math.nan, budget=1.0, seed=0),
        lambda: PopulationGrowth(law=LAW, noise_std=0.1, budget=-1.0, seed=0),
        lambda: PopulationGrowth(law=LAW, noise_std=0.1, budget=math.inf, seed=0),
    ],
)
def test_invalid_construction_is_rejected(build: Callable[[], PopulationGrowth]) -> None:
    with pytest.raises(ValueError, match=r"."):
        build()


def test_invalid_law_names_the_offending_parameter() -> None:
    with pytest.raises(ValueError, match="capacity"):
        Logistic(rate=1.0, capacity=-5.0)


@given(n0=st.floats(min_value=1.0, max_value=1000.0), times=valid_times)
def test_cost_follows_the_formula(n0: float, times: tuple[float, ...]) -> None:
    obs = make().run(GrowthExperiment(n0=n0, times=times))
    assert obs.cost == pytest.approx(1.0 + 0.1 * len(times))


@given(
    n0=st.floats(min_value=1.0, max_value=1000.0),
    times=valid_times,
    bad=st.sampled_from([0.0, 1000.5, math.nan, -1.0]),
)
def test_refused_experiments_change_neither_budget_nor_noise_stream(
    n0: float, times: tuple[float, ...], bad: float
) -> None:
    probed = make(noise=0.2, budget=50.0, seed=5)
    control = make(noise=0.2, budget=50.0, seed=5)
    with pytest.raises(InvalidExperiment):
        probed.run(GrowthExperiment(n0=bad, times=times))
    with pytest.raises(BudgetExceeded):
        make(noise=0.2, budget=0.5, seed=5).run(GrowthExperiment(n0=n0, times=times))
    assert probed.remaining_budget == 50.0
    experiment = GrowthExperiment(n0=n0, times=times)
    assert probed.run(experiment).values == control.run(experiment).values


@given(n0=st.floats(min_value=1.0, max_value=1000.0), times=valid_times)
def test_trajectories_move_monotonically_towards_capacity(
    n0: float, times: tuple[float, ...]
) -> None:
    for law in (Logistic(0.8, 200.0), Gompertz(0.8, 200.0), Richards(0.8, 200.0, 2.0)):
        values = (
            PopulationGrowth(law=law, noise_std=0.0, budget=BIG, seed=0)
            .run(GrowthExperiment(n0=n0, times=times))
            .values
        )
        sign = 1.0 if n0 < 200.0 else -1.0
        path = (n0, *values)
        assert all(sign * (b - a) >= -1e-9 * 1000.0 for a, b in zip(path, path[1:], strict=False))
        assert all(math.isfinite(v) and v > 0 for v in values)


@pytest.mark.parametrize(
    "law",
    [Logistic(0.7, 150.0), Gompertz(0.7, 150.0), Richards(0.7, 150.0, 3.5)],
)
def test_starting_at_capacity_remains_constant(law: Logistic | Gompertz | Richards) -> None:
    env = PopulationGrowth(law=law, noise_std=0.0, budget=BIG, seed=0)
    obs = env.run(GrowthExperiment(n0=150.0, times=(0.5, 5.0, 15.0, 20.0)))
    assert all(v == pytest.approx(150.0, rel=1e-12) for v in obs.values)


def test_richards_with_unit_shape_matches_logistic_trajectory() -> None:
    times = (0.5, 2.0, 5.0, 10.0, 20.0)
    exp = GrowthExperiment(n0=12.0, times=times)
    logistic = PopulationGrowth(Logistic(0.9, 250.0), noise_std=0.0, budget=BIG, seed=0).run(exp)
    richards = PopulationGrowth(Richards(0.9, 250.0, 1.0), noise_std=0.0, budget=BIG, seed=0).run(
        exp
    )
    assert richards.values == pytest.approx(logistic.values, rel=1e-12)


@pytest.mark.parametrize(
    ("build", "field"),
    [
        (lambda: Gompertz(rate=0.0, capacity=100.0), "rate"),
        (lambda: Gompertz(rate=1.0, capacity=math.nan), "capacity"),
        (lambda: Richards(rate=1.0, capacity=100.0, shape=0.0), "shape"),
        (lambda: Richards(rate=1.0, capacity=100.0, shape=math.inf), "shape"),
    ],
)
def test_invalid_growth_law_parameters_name_offending_field(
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
        (5.0, 2.0),
        (20.1,),
        tuple(0.3 * (i + 1) for i in range(51)),
    ],
)
def test_invalid_measurement_times_are_refused_without_charge(times: tuple[float, ...]) -> None:
    env = make(budget=5.0)
    with pytest.raises(InvalidExperiment):
        env.run(GrowthExperiment(n0=10.0, times=times))
    assert env.remaining_budget == 5.0


def test_invalid_growth_experiment_takes_precedence_over_zero_budget() -> None:
    env = make(budget=0.0)
    with pytest.raises(InvalidExperiment):
        env.run(GrowthExperiment(n0=0.5, times=(1.0,)))


def test_seeded_growth_noise_is_reproducible_and_distinct_per_seed() -> None:
    exp = GrowthExperiment(n0=20.0, times=(1.0, 3.0, 6.0))
    first = make(noise=0.2, seed=7).run(exp)
    repeat = make(noise=0.2, seed=7).run(exp)
    other = make(noise=0.2, seed=8).run(exp)
    assert first == repeat
    assert first.values != other.values
