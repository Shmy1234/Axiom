import math
from collections.abc import Sequence

import numpy as np
import numpy.typing as npt
from scipy.optimize import least_squares

from axiom.envs import Law
from axiom.hypotheses.data import DomainExperiment, DomainObservation, observed_log
from axiom.hypotheses.library import Candidate

Data = Sequence[tuple[DomainExperiment, DomainObservation]]
_TOLERANCE = 1e-14


def _residuals(
    candidate: Candidate,
    data: Data,
    observed: npt.NDArray[np.float64],
    log_params: npt.NDArray[np.float64],
) -> npt.NDArray[np.float64]:
    law = candidate.build([float(p) for p in np.exp(log_params)])
    predicted = np.concatenate([candidate.predict(law, e) for e, _ in data])
    return np.asarray(predicted - observed)


def observed_vector(data: Data) -> npt.NDArray[np.float64]:
    return np.concatenate([observed_log(o) for _, o in data])


def fit_candidate(
    candidate: Candidate, data: Data, observed: npt.NDArray[np.float64]
) -> tuple[Law, float]:
    low, high = (np.log([b[i] for b in candidate.bounds]) for i in (0, 1))
    best_rss = math.inf
    best_params = np.exp(np.log(candidate.starts[0]))
    for start in candidate.starts:
        result = least_squares(
            lambda u: _residuals(candidate, data, observed, u),
            np.log(start),
            bounds=(low, high),
            xtol=_TOLERANCE,
            ftol=_TOLERANCE,
            gtol=_TOLERANCE,
        )
        rss = float(np.sum(result.fun**2))
        if rss < best_rss:
            best_rss, best_params = rss, np.exp(result.x)
    clipped = np.clip(best_params, np.exp(low), np.exp(high))
    return candidate.build([float(p) for p in clipped]), best_rss
