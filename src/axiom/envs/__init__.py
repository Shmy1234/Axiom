"""Controllable experimental environments (docs/spec.md, Milestone 1).

This module currently holds the agreed public interface only; behaviour is
implemented by the Milestone 1 ticket.
"""

import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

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
    """Damped harmonic oscillator x'' = -k x - c x' with hidden k and c.

    Method: the exact closed-form solution, evaluated per damping regime, rather
    than a numerical ODE solver. With alpha = c/2 and D = k - alpha^2 the solution is

        x(t) = exp(-alpha t) * (x0 * C(t) + (v0 + alpha x0) * S(t)),

    where (C, S) = (cos wt, sin(wt)/w) for D > 0 (w = sqrt(D)), (cosh st, sinh(st)/s)
    for D < 0 (s = sqrt(-D)), and (1, t) for D == 0. S is evaluated as t * sinc-like
    ratios (sin z / z, sinh z / z with z = w t or s t), which are continuous through
    the critical case, so near-critical damping loses no accuracy to cancellation.
    Because k > 0, s < alpha and exp(-alpha t) * cosh(st) never overflows for sane
    parameters. Errors are at the level of float rounding (about 1e-15 relative),
    far inside the 1e-6 target, and need no step-size control.

    Measurements add independent Gaussian noise from an instance-owned numpy
    Generator seeded at construction.
    """

    BASE_COST = 1.0
    COST_PER_MEASUREMENT = 0.1
    MAX_ABS_INITIAL = 10.0
    MAX_TIME = 20.0
    MAX_MEASUREMENTS = 50
    _TOLERANCE = 1e-9  # float slack so an exactly affordable experiment is not refused

    def __init__(
        self, stiffness: float, damping: float, noise_std: float, budget: float, seed: int
    ) -> None:
        if not (math.isfinite(stiffness) and stiffness > 0):
            raise ValueError("stiffness must be finite and > 0")
        if not (math.isfinite(damping) and damping >= 0):
            raise ValueError("damping must be finite and >= 0")
        if not (math.isfinite(noise_std) and noise_std >= 0):
            raise ValueError("noise_std must be finite and >= 0")
        if not (math.isfinite(budget) and budget >= 0):
            raise ValueError("budget must be finite and >= 0")
        self._k = float(stiffness)
        self._c = float(damping)
        self._noise_std = float(noise_std)
        self._remaining = float(budget)
        self._rng = np.random.default_rng(seed)

    @property
    def remaining_budget(self) -> float:
        return self._remaining

    def run(self, experiment: Experiment) -> Observation:
        self._validate(experiment)
        n = len(experiment.times)
        cost = self.BASE_COST + self.COST_PER_MEASUREMENT * n
        if cost > self._remaining + self._TOLERANCE:
            raise BudgetExceeded(f"experiment costs {cost}, remaining budget {self._remaining}")
        self._remaining = max(0.0, self._remaining - cost)
        truth = self._trajectory(experiment.x0, experiment.v0, np.asarray(experiment.times))
        noise = self._rng.normal(0.0, self._noise_std, size=n)
        return Observation(values=tuple(float(v) for v in truth + noise), cost=cost)

    def _validate(self, e: Experiment) -> None:
        lim = self.MAX_ABS_INITIAL
        for name, v in (("x0", e.x0), ("v0", e.v0)):
            if not (math.isfinite(v) and -lim <= v <= lim):
                raise InvalidExperiment(f"{name} must be within [-{lim}, {lim}]")
        if not 1 <= len(e.times) <= self.MAX_MEASUREMENTS:
            raise InvalidExperiment(f"need 1 to {self.MAX_MEASUREMENTS} measurement times")
        previous = 0.0
        for t in e.times:
            if not (math.isfinite(t) and previous < t <= self.MAX_TIME):
                raise InvalidExperiment(
                    f"times must be strictly increasing and within (0, {self.MAX_TIME}]"
                )
            previous = t

    def _trajectory(
        self, x0: float, v0: float, t: npt.NDArray[np.float64]
    ) -> npt.NDArray[np.float64]:
        alpha = self._c / 2.0
        disc = self._k - alpha * alpha
        b = v0 + alpha * x0
        decay = np.exp(-alpha * t)
        if disc > 0:
            w = math.sqrt(disc)
            z = w * t
            return np.asarray(decay * (x0 * np.cos(z) + b * t * np.sinc(z / math.pi)))
        s = math.sqrt(-disc)
        z = s * t
        ratio = np.ones_like(z)
        nonzero = z != 0
        ratio[nonzero] = np.sinh(z[nonzero]) / z[nonzero]
        return np.asarray(decay * (x0 * np.cosh(z) + b * t * ratio))
