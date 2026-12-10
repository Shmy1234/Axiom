import math
from collections.abc import Sequence

import numpy as np
import numpy.typing as npt
from scipy.optimize import least_squares

from axiom.envs import Law
from axiom.hypotheses.data import DomainExperiment, DomainObservation, observed_log
from axiom.hypotheses.library import Candidate

Data = Sequence[tuple[DomainExperiment, DomainObservation]]
Array = npt.NDArray[np.float64]
_TOLERANCE = 1e-12
_STEP = 1e-7
_REFINED_STARTS = 3


def observed_vector(data: Data) -> Array:
    return np.concatenate([observed_log(o) for _, o in data])


def _squared_errors(predicted: Array, observed: Array) -> Array:
    errors = np.sum((predicted - observed) ** 2, axis=1)
    return np.where(np.isfinite(errors), errors, math.inf)


def _jacobian(candidate: Candidate, experiments: Sequence[DomainExperiment], u: Array) -> Array:
    count = u.size
    shifted = np.vstack([u, u + _STEP * np.eye(count)])
    predicted = candidate.predict(np.exp(shifted), experiments)
    return np.asarray(((predicted[1:] - predicted[0]) / _STEP).T)


def fit_candidate(candidate: Candidate, data: Data, observed: Array) -> tuple[Law, float]:
    experiments = [e for e, _ in data]
    low, high = (np.log([b[i] for b in candidate.bounds]) for i in (0, 1))
    starts = np.array(candidate.starts)
    screened = _squared_errors(candidate.predict(starts, experiments), observed)
    best_rss = math.inf
    best_params = starts[0]
    for index in np.argsort(screened, kind="stable")[:_REFINED_STARTS]:
        result = least_squares(
            lambda u: candidate.predict(np.exp(u)[None, :], experiments)[0] - observed,
            np.log(starts[index]),
            jac=lambda u: _jacobian(candidate, experiments, u),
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
