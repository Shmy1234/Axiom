from collections.abc import Sequence

import numpy as np
import numpy.typing as npt

from axiom.envs import (
    HollingII,
    LotkaVolterra,
    PredatorPreyExperiment,
    log_trajectories,
)
from axiom.hypotheses.data import DomainExperiment
from axiom.hypotheses.library import Candidate, Library, Predictor, grid_starts

_FITTING_RTOL = 1e-10
_LV_BOUNDS = ((0.01, 10.0), (1e-4, 1.0), (1e-4, 1.0), (0.01, 10.0))
_HOLLING_BOUNDS = (*_LV_BOUNDS, (0.1, 10.0))
_LEVELS = (0.35, 0.65)


def _predictor(kind: type[LotkaVolterra] | type[HollingII]) -> Predictor:
    def predict(
        params: npt.NDArray[np.float64], experiments: Sequence[DomainExperiment]
    ) -> npt.NDArray[np.float64]:
        runs = [e for e in experiments if isinstance(e, PredatorPreyExperiment)]
        grid = tuple(sorted({t for e in runs for t in e.times}))
        initial = np.array([[e.prey0, e.predator0] for e in runs])
        logs = log_trajectories(kind, params, initial, grid, rtol=_FITTING_RTOL)
        columns = []
        for index, e in enumerate(runs):
            picks = [grid.index(t) for t in e.times]
            columns.append(logs[:, index, picks, 0])
            columns.append(logs[:, index, picks, 1])
        return np.concatenate(columns, axis=1)

    return predict


def predator_prey_library() -> Library:
    return Library(
        (
            Candidate(
                "lotka_volterra",
                _LV_BOUNDS,
                grid_starts(_LV_BOUNDS, _LEVELS),
                lambda p: LotkaVolterra(*p),
                _predictor(LotkaVolterra),
            ),
            Candidate(
                "holling_ii",
                _HOLLING_BOUNDS,
                grid_starts(_HOLLING_BOUNDS, _LEVELS),
                lambda p: HollingII(*p),
                _predictor(HollingII),
            ),
        )
    )
