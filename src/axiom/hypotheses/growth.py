from collections.abc import Callable, Sequence

import numpy as np
import numpy.typing as npt

from axiom.envs import Gompertz, GrowthExperiment, GrowthLaw, Logistic, growth_trajectory
from axiom.hypotheses.data import DomainExperiment
from axiom.hypotheses.library import Candidate, Library, Predictor, grid_starts

_BOUNDS = ((0.01, 10.0), (1.0, 10000.0))
_STARTS = grid_starts(_BOUNDS, (0.2, 0.5, 0.8))


def _predictor(build: Callable[[Sequence[float]], GrowthLaw]) -> Predictor:
    def predict(
        params: npt.NDArray[np.float64], experiments: Sequence[DomainExperiment]
    ) -> npt.NDArray[np.float64]:
        rows = []
        for row in params:
            law = build([float(p) for p in row])
            rows.append(
                np.concatenate(
                    [
                        np.log(growth_trajectory(law, e.n0, np.asarray(e.times)))
                        for e in experiments
                        if isinstance(e, GrowthExperiment)
                    ]
                )
            )
        return np.asarray(rows)

    return predict


def growth_library() -> Library:
    return Library(
        (
            Candidate(
                "logistic",
                _BOUNDS,
                _STARTS,
                lambda p: Logistic(*p),
                _predictor(lambda p: Logistic(*p)),
            ),
            Candidate(
                "gompertz",
                _BOUNDS,
                _STARTS,
                lambda p: Gompertz(*p),
                _predictor(lambda p: Gompertz(*p)),
            ),
        )
    )
