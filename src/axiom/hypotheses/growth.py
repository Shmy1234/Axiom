import numpy as np
import numpy.typing as npt

from axiom.envs import Gompertz, GrowthExperiment, Law, Logistic, growth_trajectory
from axiom.hypotheses.data import DomainExperiment
from axiom.hypotheses.library import Candidate, Library, grid_starts

_BOUNDS = ((0.01, 10.0), (1.0, 10000.0))
_STARTS = grid_starts(_BOUNDS, (0.2, 0.5, 0.8))


def _predict(law: Law, experiment: DomainExperiment) -> npt.NDArray[np.float64]:
    assert isinstance(experiment, GrowthExperiment)
    assert isinstance(law, Logistic | Gompertz)
    return np.log(growth_trajectory(law, experiment.n0, np.asarray(experiment.times)))


def growth_library() -> Library:
    return Library(
        (
            Candidate("logistic", _BOUNDS, _STARTS, lambda p: Logistic(*p), _predict),
            Candidate("gompertz", _BOUNDS, _STARTS, lambda p: Gompertz(*p), _predict),
        )
    )
