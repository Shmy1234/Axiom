import math
from collections.abc import Sequence
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, Any, cast

import numpy as np
import numpy.typing as npt

if TYPE_CHECKING:
    from _typeshed import DataclassInstance

BASE_COST = 1.0
COST_PER_MEASUREMENT = 0.1
MAX_TIME = 20.0
MAX_MEASUREMENTS = 50
INITIAL_LOW = 1.0
GROWTH_INITIAL_HIGH = 1000.0
PREDATOR_PREY_INITIAL_HIGH = 200.0
_TOLERANCE = 1e-9


class InvalidExperiment(ValueError):
    pass


class BudgetExceeded(RuntimeError):
    pass


@dataclass(frozen=True)
class Observation:
    values: tuple[float, ...]
    cost: float


def measurement_cost(measurements: int) -> float:
    return BASE_COST + COST_PER_MEASUREMENT * measurements


def validate_times(times: Sequence[float]) -> None:
    if not 1 <= len(times) <= MAX_MEASUREMENTS:
        raise InvalidExperiment(f"need 1 to {MAX_MEASUREMENTS} measurement times")
    previous = 0.0
    for t in times:
        if not (math.isfinite(t) and previous < t <= MAX_TIME):
            raise InvalidExperiment(f"times must be strictly increasing and within (0, {MAX_TIME}]")
        previous = t


def validate_initial(name: str, value: float, low: float, high: float) -> None:
    if not (math.isfinite(value) and low <= value <= high):
        raise InvalidExperiment(f"{name} must be within [{low}, {high}]")


def require_non_negative(name: str, value: float) -> None:
    if not (math.isfinite(value) and value >= 0):
        raise ValueError(f"{name} must be finite and >= 0")


class PositiveParameters:
    __slots__ = ()

    def __post_init__(self) -> None:
        for field in fields(cast("DataclassInstance", self)):
            value = getattr(self, field.name)
            if not (math.isfinite(value) and value > 0):
                raise ValueError(f"{field.name} must be finite and > 0")


class Budget:
    def __init__(self, total: float) -> None:
        require_non_negative("budget", total)
        self._remaining = float(total)

    @property
    def remaining(self) -> float:
        return self._remaining

    def charge(self, cost: float) -> None:
        if cost > self._remaining + _TOLERANCE:
            raise BudgetExceeded(f"experiment costs {cost}, remaining budget {self._remaining}")
        self._remaining = max(0.0, self._remaining - cost)


class LogNoise:
    def __init__(self, std: float, seed: int) -> None:
        require_non_negative("noise_std", std)
        self._std = float(std)
        self._rng = np.random.default_rng(seed)

    def apply(self, truth: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        errors: Any = self._rng.normal(0.0, self._std, size=truth.shape)
        return np.asarray(truth * np.exp(errors))
