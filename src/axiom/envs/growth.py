import numpy as np
import numpy.typing as npt

from axiom.envs.contract import (
    GROWTH_INITIAL_HIGH,
    INITIAL_LOW,
    Budget,
    LogNoise,
    Observation,
    measurement_cost,
    validate_initial,
    validate_times,
)
from axiom.envs.populations import Gompertz, GrowthExperiment, GrowthLaw, Logistic, Richards


def _logistic_fraction(
    u0: float, rate: float, t: npt.NDArray[np.float64]
) -> npt.NDArray[np.float64]:
    return np.asarray(1.0 / (1.0 + (1.0 / u0 - 1.0) * np.exp(-rate * t)))


def growth_trajectory(
    law: GrowthLaw, n0: float, t: npt.NDArray[np.float64]
) -> npt.NDArray[np.float64]:
    match law:
        case Logistic(rate, capacity):
            return np.asarray(capacity * _logistic_fraction(n0 / capacity, rate, t))
        case Gompertz(rate, capacity):
            return np.asarray(capacity * np.exp(np.log(n0 / capacity) * np.exp(-rate * t)))
        case Richards(rate, capacity, shape):
            u0 = (n0 / capacity) ** shape
            return np.asarray(capacity * _logistic_fraction(u0, rate, t) ** (1.0 / shape))


class PopulationGrowth:
    def __init__(self, law: GrowthLaw, noise_std: float, budget: float, seed: int) -> None:
        self._law = law
        self._budget = Budget(budget)
        self._noise = LogNoise(noise_std, seed)

    @property
    def remaining_budget(self) -> float:
        return self._budget.remaining

    def run(self, experiment: GrowthExperiment) -> Observation:
        validate_initial("n0", experiment.n0, INITIAL_LOW, GROWTH_INITIAL_HIGH)
        validate_times(experiment.times)
        cost = measurement_cost(len(experiment.times))
        self._budget.charge(cost)
        truth = growth_trajectory(self._law, experiment.n0, np.asarray(experiment.times))
        return Observation(values=tuple(float(v) for v in self._noise.apply(truth)), cost=cost)
