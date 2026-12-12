import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from axiom.envs import GrowthExperiment, Observation, PredatorPreyObservation
from axiom.hypotheses import DomainExperiment, DomainObservation, Library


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
    adequate: bool = True


@dataclass(frozen=True, slots=True)
class Episode:
    steps: tuple[Step, ...]
    decision: str | None
    settings: EpisodeSettings
    seed: int

    def to_json(self) -> str:
        return episode_json(self)


SCHEMA_VERSION = 1
LABEL = "synthetic simulation"


def _experiment(experiment: DomainExperiment) -> dict[str, Any]:
    if isinstance(experiment, GrowthExperiment):
        return {"n0": experiment.n0, "times": list(experiment.times)}
    return {
        "prey0": experiment.prey0,
        "predator0": experiment.predator0,
        "times": list(experiment.times),
    }


def _observation(observation: DomainObservation) -> dict[str, Any]:
    if isinstance(observation, PredatorPreyObservation):
        return {
            "prey": list(observation.prey),
            "predator": list(observation.predator),
            "cost": observation.cost,
        }
    assert isinstance(observation, Observation)
    return {"values": list(observation.values), "cost": observation.cost}


def _settings(settings: EpisodeSettings, seed: int) -> dict[str, Any]:
    return {
        "library": list(settings.library.names),
        "noise_std": settings.noise_std,
        "times": list(settings.times),
        "pool_size": settings.pool_size,
        "threshold": settings.threshold,
        "seed": seed,
    }


def _step(step: Step) -> dict[str, Any]:
    return {
        "experiment": _experiment(step.experiment),
        "observation": _observation(step.observation),
        "spent": step.spent,
        "posterior": dict(step.posterior),
        "adequate": step.adequate,
    }


def episode_json(episode: Episode) -> str:
    record = {
        "schema": SCHEMA_VERSION,
        "label": LABEL,
        "settings": _settings(episode.settings, episode.seed),
        "steps": [_step(s) for s in episode.steps],
        "decision": episode.decision,
    }
    return json.dumps(record, sort_keys=True, allow_nan=False)
