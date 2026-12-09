from dataclasses import fields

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
_LOG_LIMIT = 50.0

LawKind = type[LotkaVolterra] | type[HollingII] | type[HollingIII]


def _intake_per_prey(
    kind: LawKind,
    predation: npt.NDArray[np.float64],
    handling: npt.NDArray[np.float64],
    prey: npt.NDArray[np.float64],
) -> npt.NDArray[np.float64]:
    if kind is LotkaVolterra:
        return np.ones_like(prey)
    if kind is HollingII:
        return np.asarray(1.0 / (1.0 + predation * handling * prey))
    return np.asarray(prey / (1.0 + predation * handling * prey * prey))


def log_trajectories(
    kind: LawKind,
    params: npt.NDArray[np.float64],
    initial: npt.NDArray[np.float64],
    times: tuple[float, ...],
    rtol: float = _RTOL,
) -> npt.NDArray[np.float64]:
    batch, experiments = params.shape[0], initial.shape[0]
    growth, predation, conversion, death = (params[:, i, None] for i in range(4))
    handling = params[:, 4, None] if params.shape[1] > 4 else np.zeros_like(growth)

    def rates(_: float, flat: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        state = np.clip(flat.reshape(batch, experiments, 2), -_LOG_LIMIT, _LOG_LIMIT)
        prey, predator = np.exp(state[..., 0]), np.exp(state[..., 1])
        intake = _intake_per_prey(kind, predation, handling, prey)
        prey_rate = growth - predation * intake * predator
        predator_rate = conversion * intake * prey - death
        return np.stack([prey_rate, predator_rate], axis=-1).ravel()

    start = np.broadcast_to(np.log(initial), (batch, experiments, 2)).ravel()
    solution = solve_ivp(
        rates,
        (0.0, times[-1]),
        start,
        method="DOP853",
        t_eval=np.asarray(times),
        rtol=rtol,
        atol=_ATOL,
    )
    if not solution.success:
        raise ArithmeticError(solution.message)
    return np.asarray(solution.y.reshape(batch, experiments, 2, len(times)).transpose(0, 1, 3, 2))


def _parameters(law: PredatorPreyLaw) -> list[float]:
    return [float(getattr(law, field.name)) for field in fields(law)]


def predator_prey_trajectory(
    law: PredatorPreyLaw, prey0: float, predator0: float, times: tuple[float, ...]
) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    logs = log_trajectories(
        type(law), np.array([_parameters(law)]), np.array([[prey0, predator0]]), times
    )
    return np.exp(logs[0, 0, :, 0]), np.exp(logs[0, 0, :, 1])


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
