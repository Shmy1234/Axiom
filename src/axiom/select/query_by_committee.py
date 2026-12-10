from collections.abc import Sequence

import numpy as np

from axiom.hypotheses import Belief, DomainExperiment
from axiom.select.committee import build_committee
from axiom.select.protocol import require_candidates


class QueryByCommittee:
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
            centre = committee.weights @ means / committee.weights.sum()
            scores.append(float(committee.weights @ np.sum((means - centre) ** 2, axis=1)))
        return int(np.argmax(scores))
