from collections.abc import Sequence
from typing import Protocol

from axiom.hypotheses import Belief, DomainExperiment


class Selector(Protocol):
    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int: ...


def require_candidates(candidates: Sequence[DomainExperiment]) -> None:
    if not candidates:
        raise ValueError("candidates must not be empty")
