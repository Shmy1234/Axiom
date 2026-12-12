import math
from collections.abc import Sequence

import numpy as np

from axiom.hypotheses.belief import Belief, bic_posterior, decide, fit_is_adequate
from axiom.hypotheses.data import DomainExperiment, DomainObservation, observed_log
from axiom.hypotheses.fitting import fit_candidate, observed_vector
from axiom.hypotheses.growth import growth_library
from axiom.hypotheses.library import Library
from axiom.hypotheses.predator_prey import predator_prey_library
from axiom.hypotheses.prediction import predict_log, predict_logs

__all__ = [
    "Belief",
    "DomainExperiment",
    "DomainObservation",
    "Library",
    "decide",
    "fit",
    "growth_library",
    "predict_log",
    "predict_logs",
    "predator_prey_library",
]


def fit(
    library: Library,
    data: Sequence[tuple[DomainExperiment, DomainObservation]],
    noise_std: float,
) -> Belief:
    if not (math.isfinite(noise_std) and noise_std > 0):
        raise ValueError("noise_std must be finite and > 0")
    names = library.names
    if not data:
        return Belief({name: 1.0 / len(names) for name in names}, {})
    observed = observed_vector(data)
    fits = {c.name: fit_candidate(c, data, observed) for c in library.candidates}
    posterior = bic_posterior(
        {name: rss for name, (_, rss) in fits.items()},
        {c.name: c.parameter_count for c in library.candidates},
        observed.size,
        noise_std,
    )
    laws = {name: law for name, (law, _) in fits.items()}
    best = laws[max(posterior, key=lambda k: posterior[k])]
    experiments = [e for e, _ in data]
    residuals = tuple(
        float(np.sum((predicted - observed_log(o)) ** 2)) / noise_std**2
        for predicted, (_, o) in zip(predict_logs(best, experiments), data, strict=True)
    )
    return Belief(
        posterior,
        laws,
        fit_is_adequate(min(rss for _, rss in fits.values()), observed.size, noise_std),
        residuals,
    )
