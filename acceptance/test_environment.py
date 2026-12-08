"""Milestone 1 acceptance tests (docs/spec.md, FR-1..FR-6).

Human-owned and protected. Expected values come from independent sources: closed-form
solutions checked against a high-precision ODE integration (scipy DOP853, rtol=1e-12)
when these tests were written.

Pending until the human activates them: remove `pytestmark` below (protected change).
Implementers run them for real with:  pytest --runxfail acceptance/
"""

import math
import statistics

import pytest

from axiom.envs import (
    BudgetExceeded,
    DampedOscillator,
    Experiment,
    InvalidExperiment,
)

pytestmark = pytest.mark.xfail(strict=True, reason="pending: Milestone 1 not implemented yet")

BIG_BUDGET = 1_000_000.0


def test_undamped_noise_free_matches_known_values() -> None:
    env = DampedOscillator(stiffness=1.0, damping=0.0, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    obs = env.run(Experiment(x0=1.0, v0=0.0, times=(math.pi / 2, math.pi)))
    assert obs.values[0] == pytest.approx(0.0, abs=1e-6)
    assert obs.values[1] == pytest.approx(-1.0, abs=1e-6)


def test_damped_noise_free_matches_reference() -> None:
    env = DampedOscillator(stiffness=1.0, damping=0.2, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    obs = env.run(Experiment(x0=1.0, v0=0.0, times=(1.0, 2.5)))
    assert obs.values[0] == pytest.approx(0.568971890946, abs=1e-6)
    assert obs.values[1] == pytest.approx(-0.570415688681, abs=1e-6)


def test_noise_is_unbiased_with_configured_scale() -> None:
    times = tuple(0.4 * (i + 1) for i in range(50))
    clean = DampedOscillator(stiffness=2.0, damping=0.3, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    noisy = DampedOscillator(stiffness=2.0, damping=0.3, noise_std=0.05, budget=BIG_BUDGET, seed=11)
    residuals: list[float] = []
    for i in range(20):
        exp = Experiment(x0=1.0 + 0.1 * i, v0=-0.5, times=times)
        truth = clean.run(exp).values
        measured = noisy.run(exp).values
        residuals.extend(m - t for m, t in zip(measured, truth, strict=True))
    assert len(residuals) == 1000
    assert abs(statistics.fmean(residuals)) < 0.01
    assert 0.045 < statistics.stdev(residuals) < 0.055


def test_cost_and_remaining_budget() -> None:
    env = DampedOscillator(stiffness=1.0, damping=0.1, noise_std=0.0, budget=10.0, seed=0)
    obs = env.run(Experiment(x0=0.5, v0=0.0, times=(1.0, 2.0, 3.0)))
    assert obs.cost == pytest.approx(1.3)
    assert env.remaining_budget == pytest.approx(8.7)
    assert len(obs.values) == 3


def test_over_budget_refused_without_charge() -> None:
    env = DampedOscillator(stiffness=1.0, damping=0.1, noise_std=0.0, budget=2.0, seed=0)
    env.run(Experiment(x0=0.5, v0=0.0, times=(1.0, 2.0)))  # cost 1.2
    with pytest.raises(BudgetExceeded):
        env.run(Experiment(x0=0.5, v0=0.0, times=(1.0,)))  # cost 1.1 > 0.8
    assert env.remaining_budget == pytest.approx(0.8)


@pytest.mark.parametrize(
    ("x0", "v0", "times"),
    [
        (11.0, 0.0, (1.0,)),
        (0.0, -10.5, (1.0,)),
        (0.0, 0.0, ()),
        (0.0, 0.0, (2.0, 1.0)),
        (0.0, 0.0, (1.0, 1.0)),
        (0.0, 0.0, (0.0,)),
        (0.0, 0.0, (20.5,)),
        (0.0, 0.0, tuple(0.1 * (i + 1) for i in range(51))),
    ],
)
def test_invalid_experiments_refused(x0: float, v0: float, times: tuple[float, ...]) -> None:
    env = DampedOscillator(stiffness=1.0, damping=0.1, noise_std=0.0, budget=10.0, seed=0)
    with pytest.raises(InvalidExperiment):
        env.run(Experiment(x0=x0, v0=v0, times=times))
    assert env.remaining_budget == pytest.approx(10.0)


def test_same_seed_reproduces_and_different_seed_differs() -> None:
    exps = [Experiment(x0=1.0, v0=0.2 * i, times=(0.5, 1.5, 3.0)) for i in range(5)]

    def run_all(seed: int) -> list[tuple[float, ...]]:
        env = DampedOscillator(stiffness=3.0, damping=0.4, noise_std=0.1, budget=100.0, seed=seed)
        return [env.run(e).values for e in exps]

    assert run_all(42) == run_all(42)
    assert run_all(42) != run_all(43)
