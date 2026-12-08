"""Controllable experimental environments (docs/spec.md, Milestone 1).

Provides the DampedOscillator environment with seeded noise, validation and a
measurement budget, plus the immutable Experiment and Observation types.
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

    where (C, S) = (cos wt, sin(wt)/w) for D > 0 (w = sqrt(D)) and (1, t) for D == 0.
    For D < 0 (s = sqrt(-D)) the cosh/sinh form overflows while exp(-alpha t)
    underflows, so the equivalent form exp(r1 t) * (x0 + (v0 - r1 x0) g) is used, with
    r1 = -alpha + s and g = (1 - exp(-2 s t)) / (2 s) evaluated via expm1. All
    exponentials are <= 1 and g is continuous through the critical case, so neither
    overflow nor near-critical cancellation loses accuracy. Errors are at the level of
    float rounding (about 1e-15 relative),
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
        # Overdamped: with slow root r1 = -alpha + s,
        # x = exp(r1 t) * (x0 + (v0 - r1 x0) * g), g = (1 - exp(-2 s t)) / (2 s).
        # Every exponential is <= 1 (no overflow/underflow product) and g = t * (-expm1(-2z)) / (2z)
        # is stable down to z = 0 (critical damping).
        s = math.sqrt(-disc)
        r1 = -alpha + s
        z = s * t
        ratio = np.ones_like(z)
        nonzero = z != 0
        ratio[nonzero] = -np.expm1(-2.0 * z[nonzero]) / (2.0 * z[nonzero])
        return np.asarray(np.exp(r1 * t) * (x0 + (v0 - r1 * x0) * t * ratio))
