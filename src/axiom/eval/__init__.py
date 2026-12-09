from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from axiom.envs import PopulationGrowth, PredatorPrey
from axiom.hypotheses import DomainExperiment, DomainObservation, Library
from axiom.select import Selector

__all__ = [
    "Episode",
    "EpisodeSettings",
    "Step",
    "mean_interval",
    "run_episode",
    "wilson_interval",
]


@dataclass(frozen=True, slots=True)
class EpisodeSettings:
    library: Library
    noise_std: float
    times: tuple[float, ...]
    pool_size: int
    threshold: float = 0.95


@dataclass(frozen=True, slots=True)
class Step:
    experiment: DomainExperiment
    observation: DomainObservation
    spent: float
    posterior: Mapping[str, float]


@dataclass(frozen=True, slots=True)
class Episode:
    steps: tuple[Step, ...]
    decision: str | None

    def to_json(self) -> str:
        raise NotImplementedError


def run_episode(
    environment: PopulationGrowth | PredatorPrey,
    selector: Selector,
    settings: EpisodeSettings,
    seed: int,
) -> Episode:
    raise NotImplementedError


def wilson_interval(successes: int, trials: int) -> tuple[float, float]:
    raise NotImplementedError


def mean_interval(values: Sequence[float]) -> tuple[float, float, float]:
    raise NotImplementedError
