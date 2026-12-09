from collections.abc import Sequence

from axiom.hypotheses import Belief, DomainExperiment
from axiom.select.protocol import Selector
from axiom.select.random_selector import RandomSelector
from axiom.select.space_filling import SpaceFillingSelector

__all__ = [
    "ExpectedInformationGain",
    "QueryByCommittee",
    "RandomSelector",
    "Selector",
    "SpaceFillingSelector",
]


class QueryByCommittee:
    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        raise NotImplementedError


class ExpectedInformationGain:
    def __init__(self, noise_std: float, samples: int, seed: int) -> None:
        raise NotImplementedError

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        raise NotImplementedError
