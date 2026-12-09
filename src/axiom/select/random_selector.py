from collections.abc import Sequence

import numpy as np

from axiom.hypotheses import Belief, DomainExperiment
from axiom.select.protocol import require_candidates


class RandomSelector:
    def __init__(self, seed: int) -> None:
        self._rng = np.random.default_rng(seed)

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        require_candidates(candidates)
        return int(self._rng.integers(len(candidates)))
