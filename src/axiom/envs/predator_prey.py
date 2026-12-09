import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

from axiom.envs.contract import (
    INITIAL_LOW,
    PREDATOR_PREY_INITIAL_HIGH,
    Budget,
    LogNoise,
    measurement_cost,
    validate_initial,
    validate_times,
)
from axiom.envs.populations import (
    HollingII,
    HollingIII,
    LotkaVolterra,
    PredatorPreyExperiment,
    PredatorPreyLaw,
    PredatorPreyObservation,
)

_RTOL = 1e-11
_ATOL = 1e-11


def _intake_per_prey(law: PredatorPreyLaw, prey: float) -> float:
    match law:
        case LotkaVolterra():
            return 1.0
        case HollingII(_, predation, _, _, handling):
            return 1.0 / (1.0 + predation * handling * prey)
        case HollingIII(_, predation, _, _, handling):
            return prey / (1.0 + predation * handling * prey * prey)


def _log_rates(law: PredatorPreyLaw, _: float, state: npt.NDArray[np.float64]) -> list[float]:
    prey = float(np.exp(state[0]))
    predator = float(np.exp(state[1]))
    intake = _intake_per_prey(law, prey)
    return [
        law.prey_growth - law.predation * intake * predator,
        law.conversion * intake * prey - law.predator_death,
    ]


def predator_prey_trajectory(
    law: PredatorPreyLaw, prey0: float, predator0: float, times: tuple[float, ...]
) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    solution = solve_ivp(
        lambda t, state: _log_rates(law, t, state),
        (0.0, times[-1]),
        [np.log(prey0), np.log(predator0)],
        method="DOP853",
        t_eval=np.asarray(times),
        rtol=_RTOL,
        atol=_ATOL,
    )
    if not solution.success:
        raise ArithmeticError(solution.message)
    return np.exp(solution.y[0]), np.exp(solution.y[1])


class PredatorPrey:
    def __init__(self, law: PredatorPreyLaw, noise_std: float, budget: float, seed: int) -> None:
        self._law = law
        self._budget = Budget(budget)
        self._noise = LogNoise(noise_std, seed)

    @property
    def remaining_budget(self) -> float:
        return self._budget.remaining

    def run(self, experiment: PredatorPreyExperiment) -> PredatorPreyObservation:
        for name, value in (("prey0", experiment.prey0), ("predator0", experiment.predator0)):
            validate_initial(name, value, INITIAL_LOW, PREDATOR_PREY_INITIAL_HIGH)
        validate_times(experiment.times)
        cost = measurement_cost(len(experiment.times))
        self._budget.charge(cost)
        prey, predator = predator_prey_trajectory(
            self._law, experiment.prey0, experiment.predator0, experiment.times
        )
        noisy = self._noise.apply(np.stack([prey, predator]))
        return PredatorPreyObservation(
            prey=tuple(float(v) for v in noisy[0]),
            predator=tuple(float(v) for v in noisy[1]),
            cost=cost,
        )
