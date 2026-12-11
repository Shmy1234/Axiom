import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from axiom.envs import (
    BudgetExceeded,
    DampedOscillator,
    Experiment,
    InvalidExperiment,
)

BIG = 1_000_000.0


def make(
    k: float = 1.0, c: float = 0.1, noise: float = 0.0, budget: float = BIG, seed: int = 0
) -> DampedOscillator:
    return DampedOscillator(stiffness=k, damping=c, noise_std=noise, budget=budget, seed=seed)


@pytest.mark.parametrize(
    ("k", "c", "x0", "v0", "times", "expected"),
    [
        (
            1.0,
            3.0,
            1.0,
            0.5,
            (0.5, 2.0, 8.0),
            (1.045472287562841, 0.6474688378127204, 0.0656613780385411),
        ),
        (1.0, 2.0, 1.0, 0.0, (1.0,), (2.0 / math.e,)),
        (1.0, 2.0000001, 1.0, 0.0, (1.0, 5.0), (0.7357588884741112, 0.04042769603189829)),
        (1.0, 1.9999999, 1.0, 0.0, (1.0, 5.0), (0.7357588762114693, 0.04042766795711909)),
        (4.0, 0.5, -2.0, 3.0, (0.7, 15.0), (0.7366813386557877, -0.025754903110372707)),
    ],
)
def test_all_damping_regimes_match_independent_reference(
    k: float,
    c: float,
    x0: float,
    v0: float,
    times: tuple[float, ...],
    expected: tuple[float, ...],
) -> None:
    obs = make(k=k, c=c).run(Experiment(x0=x0, v0=v0, times=times))
    for got, want in zip(obs.values, expected, strict=True):
        assert got == pytest.approx(want, abs=1e-9)


@pytest.mark.parametrize(
    ("x0", "v0", "times"),
    [
        (10.0, 10.0, (20.0,)),
        (-10.0, -10.0, (1e-9,)),
        (0.0, 0.0, tuple(0.4 * (i + 1) for i in range(50))),
    ],
)
def test_boundary_experiments_are_accepted(x0: float, v0: float, times: tuple[float, ...]) -> None:
    obs = make().run(Experiment(x0=x0, v0=v0, times=times))
    assert len(obs.values) == len(times)


@pytest.mark.parametrize(
    ("x0", "v0", "times"),
    [
        (-10.0000001, 0.0, (1.0,)),
        (0.0, 10.0000001, (1.0,)),
        (math.nan, 0.0, (1.0,)),
        (0.0, math.inf, (1.0,)),
        (0.0, 0.0, (-1.0,)),
        (0.0, 0.0, (20.0000001,)),
        (0.0, 0.0, (math.nan,)),
        (0.0, 0.0, (1.0, math.inf)),
        (0.0, 0.0, (3.0, 2.0, 1.0)),
    ],
)
def test_invalid_boundaries_refused_without_charge(
    x0: float, v0: float, times: tuple[float, ...]
) -> None:
    env = make(budget=10.0)
    with pytest.raises(InvalidExperiment):
        env.run(Experiment(x0=x0, v0=v0, times=times))
    assert env.remaining_budget == 10.0


def test_experiment_exactly_affordable_is_accepted() -> None:
    env = make(budget=1.5)
    env.run(Experiment(x0=0.0, v0=1.0, times=(1.0, 2.0, 3.0, 4.0, 5.0)))
    assert env.remaining_budget == pytest.approx(0.0, abs=1e-9)


def test_invalid_is_reported_before_budget() -> None:
    env = make(budget=0.0)
    with pytest.raises(InvalidExperiment):
        env.run(Experiment(x0=99.0, v0=0.0, times=(1.0,)))


@pytest.mark.parametrize(
    ("k", "c", "noise", "budget"),
    [
        (0.0, 0.0, 0.0, 1.0),
        (-1.0, 0.0, 0.0, 1.0),
        (1.0, -0.1, 0.0, 1.0),
        (1.0, 0.0, -0.1, 1.0),
        (1.0, 0.0, 0.0, -1.0),
        (math.nan, 0.0, 0.0, 1.0),
    ],
)
def test_invalid_construction_refused(k: float, c: float, noise: float, budget: float) -> None:
    with pytest.raises(ValueError, match="must be finite"):
        DampedOscillator(stiffness=k, damping=c, noise_std=noise, budget=budget, seed=0)


valid_experiments = st.builds(
    lambda x0, v0, times: Experiment(x0=x0, v0=v0, times=tuple(sorted(times))),
    x0=st.floats(-10, 10),
    v0=st.floats(-10, 10),
    times=st.sets(st.floats(0.001, 20.0), min_size=1, max_size=50),
)


@given(exp=valid_experiments)
def test_cost_is_one_plus_a_tenth_per_measurement(exp: Experiment) -> None:
    env = make(budget=100.0)
    obs = env.run(exp)
    expected = 1.0 + 0.1 * len(exp.times)
    assert obs.cost == pytest.approx(expected)
    assert env.remaining_budget == pytest.approx(100.0 - expected)


bad_experiments = st.one_of(
    st.builds(
        Experiment,
        x0=st.floats(10.001, 1e6),
        v0=st.just(0.0),
        times=st.just((1.0,)),
    ),
    st.builds(
        Experiment,
        x0=st.just(0.0),
        v0=st.just(0.0),
        times=st.lists(st.floats(0.001, 20.0), min_size=2, max_size=5, unique=True).map(
            lambda xs: tuple(sorted(xs, reverse=True))
        ),
    ),
    st.builds(
        Experiment,
        x0=st.just(0.0),
        v0=st.just(0.0),
        times=st.just(tuple(0.1 * (i + 1) for i in range(51))),
    ),
)


@given(refused=bad_experiments)
def test_refused_experiment_changes_neither_budget_nor_noise_stream(refused: Experiment) -> None:
    probe = Experiment(x0=1.0, v0=0.0, times=(1.0, 2.0))
    control = make(noise=0.1, budget=3.0, seed=5)
    expected = control.run(probe).values

    env = make(noise=0.1, budget=3.0, seed=5)
    with pytest.raises(InvalidExperiment):
        env.run(refused)
    assert env.remaining_budget == 3.0
    assert env.run(probe).values == expected


@given(n=st.integers(1, 50))
def test_over_budget_refusal_leaves_budget_and_noise_stream_unchanged(n: int) -> None:
    expensive = Experiment(x0=1.0, v0=0.0, times=tuple(0.1 * (i + 1) for i in range(n)))
    probe = Experiment(x0=1.0, v0=0.0, times=(1.0,))
    budget = 1.1 + 0.05 * (n - 1) / 50
    budget = min(budget, 1.0 + 0.1 * n - 0.01)
    if budget < 1.1:
        budget = 1.05

    control = make(noise=0.1, budget=budget, seed=9)
    env = make(noise=0.1, budget=budget, seed=9)
    with pytest.raises(BudgetExceeded):
        env.run(expensive)
    assert env.remaining_budget == budget
    if budget >= 1.1:
        assert env.run(probe).values == control.run(probe).values


def test_strongly_overdamped_late_time_is_finite_and_correct() -> None:
    obs = make(k=1.0, c=100.0).run(Experiment(x0=1.0, v0=0.0, times=(20.0,)))
    assert obs.values[0] == pytest.approx(0.8187962713581654, abs=1e-9)


@given(
    k=st.floats(0.01, 100.0),
    c=st.floats(0.0, 1000.0),
    x0=st.floats(-10, 10),
    v0=st.floats(-10, 10),
    times=st.sets(st.floats(0.001, 20.0), min_size=1, max_size=10),
)
def test_noise_free_values_are_finite_and_energy_bounded(
    k: float, c: float, x0: float, v0: float, times: set[float]
) -> None:
    obs = make(k=k, c=c).run(Experiment(x0=x0, v0=v0, times=tuple(sorted(times))))
    bound = math.sqrt(x0**2 + v0**2 / k) * (1 + 1e-9) + 1e-9
    for v in obs.values:
        assert math.isfinite(v)
        assert abs(v) <= bound


def test_undamped_oscillator_matches_exact_harmonic_solution() -> None:
    times = (0.5, math.pi / 4.0, math.pi / 2.0, math.pi)
    obs = make(k=4.0, c=0.0).run(Experiment(x0=2.0, v0=-4.0, times=times))
    for t, got in zip(times, obs.values, strict=True):
        want = 2.0 * math.cos(2.0 * t) - 2.0 * math.sin(2.0 * t)
        assert got == pytest.approx(want, abs=1e-12)


def test_zero_initial_state_stays_zero_without_noise() -> None:
    obs = make(k=3.0, c=1.5).run(Experiment(x0=0.0, v0=0.0, times=(0.1, 2.0, 10.0, 20.0)))
    assert all(v == 0.0 for v in obs.values)


def test_critical_damping_with_nonzero_velocity_matches_closed_form() -> None:
    times = (0.25, 1.0, 4.0)
    obs = make(k=4.0, c=4.0).run(Experiment(x0=1.5, v0=-1.0, times=times))
    for t, got in zip(times, obs.values, strict=True):
        want = (1.5 + 2.0 * t) * math.exp(-2.0 * t)
        assert got == pytest.approx(want, abs=1e-12)


@pytest.mark.parametrize(
    "times",
    [
        (),
        (0.0,),
        (1.0, 1.0),
        (1.0, 2.0, 2.0),
        tuple(0.3 * (i + 1) for i in range(51)),
    ],
)
def test_empty_zero_duplicate_or_excess_times_are_refused(times: tuple[float, ...]) -> None:
    env = make(budget=10.0)
    with pytest.raises(InvalidExperiment):
        env.run(Experiment(x0=1.0, v0=0.0, times=times))
    assert env.remaining_budget == 10.0


def test_zero_budget_construction_is_allowed_and_refuses_every_experiment() -> None:
    env = make(budget=0.0)
    assert env.remaining_budget == 0.0
    with pytest.raises(BudgetExceeded):
        env.run(Experiment(x0=1.0, v0=0.0, times=(1.0,)))
    assert env.remaining_budget == 0.0


@pytest.mark.parametrize(
    ("k", "c", "noise", "budget"),
    [
        (math.inf, 0.0, 0.0, 1.0),
        (1.0, math.inf, 0.0, 1.0),
        (1.0, 0.0, math.inf, 1.0),
        (1.0, 0.0, 0.0, math.inf),
    ],
)
def test_infinite_constructor_parameters_are_rejected(
    k: float, c: float, noise: float, budget: float
) -> None:
    with pytest.raises(ValueError, match="must be finite"):
        DampedOscillator(stiffness=k, damping=c, noise_std=noise, budget=budget, seed=0)


def test_seeded_noise_reproduces_identically_and_diverges_across_seeds() -> None:
    exp = Experiment(x0=2.0, v0=-1.0, times=(1.0, 2.0, 3.0, 4.0))
    first = make(noise=0.25, seed=11).run(exp)
    repeat = make(noise=0.25, seed=11).run(exp)
    other = make(noise=0.25, seed=12).run(exp)
    assert first == repeat
    assert first.values != other.values
