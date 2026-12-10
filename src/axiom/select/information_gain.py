import math
from collections.abc import Sequence

import numpy as np
import numpy.typing as npt
from scipy.special import logsumexp

from axiom.hypotheses import Belief, DomainExperiment
from axiom.select.committee import build_committee
from axiom.select.protocol import require_candidates

Array = npt.NDArray[np.float64]


def mutual_information(means: Array, weights: Array, noise_std: float, noise: Array) -> float:
    shares = weights / weights.sum()
    log_weights = np.log(shares)
    total = 0.0
    for law in range(means.shape[0]):
        outcomes = means[law] + noise_std * noise[law]
        distances = np.sum((outcomes[:, None, :] - means[None, :, :]) ** 2, axis=2)
        energy = distances / (2.0 * noise_std**2)
        terms = -energy[:, law] - logsumexp(log_weights - energy, axis=1)
        total += float(shares[law]) * float(np.mean(terms))
    return total


class ExpectedInformationGain:
    def __init__(self, noise_std: float, samples: int, seed: int) -> None:
        if not (math.isfinite(noise_std) and noise_std > 0):
            raise ValueError("noise_std must be finite and > 0")
        if samples < 1:
            raise ValueError("samples must be >= 1")
        self._noise_std = float(noise_std)
        self._samples = samples
        self._rng = np.random.default_rng(seed)

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        require_candidates(candidates)
        committee = build_committee(belief, candidates)
        if committee.empty:
            return 0
        scores = []
        for means in committee.predictions:
            noise = self._rng.standard_normal((means.shape[0], self._samples, means.shape[1]))
            scores.append(mutual_information(means, committee.weights, self._noise_std, noise))
        return int(np.argmax(scores))
