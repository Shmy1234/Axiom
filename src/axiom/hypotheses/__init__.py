from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from axiom.envs import (
    GrowthExperiment,
    Law,
    Observation,
    PredatorPreyExperiment,
    PredatorPreyObservation,
)

__all__ = [
    "Belief",
    "DomainExperiment",
    "DomainObservation",
    "Library",
    "decide",
    "fit",
    "growth_library",
    "predator_prey_library",
]

DomainExperiment = GrowthExperiment | PredatorPreyExperiment
DomainObservation = Observation | PredatorPreyObservation


class Library:
    @property
    def names(self) -> tuple[str, ...]:
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class Belief:
    posterior: Mapping[str, float]
    laws: Mapping[str, Law]


def growth_library() -> Library:
    raise NotImplementedError


def predator_prey_library() -> Library:
    raise NotImplementedError


def fit(
    library: Library,
    data: Sequence[tuple[DomainExperiment, DomainObservation]],
    noise_std: float,
) -> Belief:
    raise NotImplementedError


def decide(belief: Belief, threshold: float = 0.95) -> str | None:
    raise NotImplementedError
