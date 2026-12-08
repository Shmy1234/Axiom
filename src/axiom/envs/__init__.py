"""Controllable experimental environments (docs/spec.md, Milestone 1).

This module currently holds the agreed public interface only; behaviour is
implemented by the Milestone 1 ticket.
"""

from dataclasses import dataclass

__all__ = [
    "BudgetExceeded",
    "DampedOscillator",
    "Experiment",
    "InvalidExperiment",
    "Observation",
]


class InvalidExperiment(ValueError):
    """The experiment violates the environment's allowed interventions."""


class BudgetExceeded(RuntimeError):
    """The experiment costs more than the remaining budget."""


@dataclass(frozen=True)
class Experiment:
    """Initial position and velocity, plus strictly increasing measurement times."""

    x0: float
    v0: float
    times: tuple[float, ...]


@dataclass(frozen=True)
class Observation:
    """Measured positions at the requested times, and what the experiment cost."""

    values: tuple[float, ...]
    cost: float


class DampedOscillator:
    """Damped harmonic oscillator x'' = -k x - c x' with hidden k and c."""

    def __init__(
        self, stiffness: float, damping: float, noise_std: float, budget: float, seed: int
    ) -> None:
        raise NotImplementedError("Milestone 1: environment not implemented yet")

    @property
    def remaining_budget(self) -> float:
        raise NotImplementedError("Milestone 1: environment not implemented yet")

    def run(self, experiment: Experiment) -> Observation:
        raise NotImplementedError("Milestone 1: environment not implemented yet")
