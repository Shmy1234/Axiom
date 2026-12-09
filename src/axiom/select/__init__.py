from collections.abc import Sequence
from typing import Protocol

from axiom.hypotheses import Belief, DomainExperiment

__all__ = [
    "ExpectedInformationGain",
    "QueryByCommittee",
    "RandomSelector",
    "Selector",
    "SpaceFillingSelector",
]


class Selector(Protocol):
    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int: ...


class RandomSelector:
    def __init__(self, seed: int) -> None:
        raise NotImplementedError

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        raise NotImplementedError


class SpaceFillingSelector:
    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        raise NotImplementedError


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
