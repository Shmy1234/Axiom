from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from axiom.hypotheses import Belief, DomainExperiment, predict_logs

Array = npt.NDArray[np.float64]


@dataclass(frozen=True)
class Committee:
    weights: Array
    predictions: tuple[Array, ...]

    @property
    def empty(self) -> bool:
        return self.weights.size == 0


def build_committee(belief: Belief, candidates: Sequence[DomainExperiment]) -> Committee:
    names = [n for n, w in belief.posterior.items() if w > 0.0 and n in belief.laws]
    if not names:
        return Committee(np.empty(0), ())
    weights = np.array([belief.posterior[n] for n in names])
    per_law = [predict_logs(belief.laws[n], candidates) for n in names]
    stacked = tuple(
        np.stack([per_law[law][c] for law in range(len(names))]) for c in range(len(candidates))
    )
    return Committee(weights, stacked)
