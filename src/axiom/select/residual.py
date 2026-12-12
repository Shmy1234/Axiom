import math
from collections.abc import Sequence

from scipy.stats import chi2

from axiom.envs import GrowthExperiment
from axiom.hypotheses import Belief, DomainExperiment
from axiom.select.protocol import require_candidates
from axiom.select.query_by_committee import QueryByCommittee

MISFIT_LEVEL = 0.99


def _coordinates(experiment: DomainExperiment) -> tuple[float, ...]:
    if isinstance(experiment, GrowthExperiment):
        return (math.log(experiment.n0),)
    return (math.log(experiment.prey0), math.log(experiment.predator0))


def _values(experiment: DomainExperiment) -> int:
    per_series = len(experiment.times)
    return per_series if isinstance(experiment, GrowthExperiment) else 2 * per_series


class ResidualSelector:
    def __init__(self) -> None:
        self._fallback = QueryByCommittee()

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        require_candidates(candidates)
        if len(belief.residuals) != len(history):
            raise ValueError("residuals must align with history")
        excess = [
            r / float(chi2.ppf(MISFIT_LEVEL, _values(e)))
            for r, e in zip(belief.residuals, history, strict=True)
        ]
        if not excess or max(excess) <= 1.0:
            return self._fallback.choose(candidates, belief, history)
        target = _coordinates(history[excess.index(max(excess))])
        distances = [math.dist(_coordinates(c), target) for c in candidates]
        return distances.index(min(distances))
