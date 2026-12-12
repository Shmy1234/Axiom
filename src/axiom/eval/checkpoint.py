import hashlib
import json
import math
from pathlib import Path

import numpy as np

from axiom.envs.contract import measurement_cost
from axiom.eval.domains import Environment
from axiom.eval.episode import _run, draw_pool
from axiom.eval.model import Episode, EpisodeSettings, Step, _experiment
from axiom.eval.report import decision_at_budget


def digest(identity: str, data: str) -> str:
    return hashlib.sha256(f"{identity}\n{data}".encode()).hexdigest()


def save(path: Path, data: str) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(data, encoding="utf-8")
    temporary.replace(path)


def replay(data: str, environment: Environment, settings: EpisodeSettings, seed: int) -> Episode:
    record = json.loads(data)
    rng = np.random.default_rng(seed)
    spent = 0.0
    steps = []
    for item in record["steps"]:
        pool = draw_pool(environment, settings, rng)
        chosen = next(e for e in pool if _experiment(e) == item["experiment"])
        observation = _run(environment, chosen)
        spent += observation.cost
        weights = item["posterior"]
        if (
            set(weights) != set(settings.library.names)
            or not all(type(w) is float and 0 <= w <= 1 for w in weights.values())
            or not math.isclose(sum(weights.values()), 1)
            or type(item["adequate"]) is not bool
        ):
            raise ValueError("invalid belief")
        steps.append(Step(chosen, observation, spent, weights, item["adequate"]))
    episode = Episode(tuple(steps), record["decision"], settings, seed)
    if (
        environment.remaining_budget >= measurement_cost(len(settings.times)) - 1e-9
        or episode.decision != decision_at_budget(episode, spent, settings.threshold)
        or episode.to_json() != data
    ):
        raise ValueError("inconsistent episode")
    return episode


def restore(
    path: Path, identity: str, environment: Environment, settings: EpisodeSettings, seed: int
) -> Episode | None:
    try:
        data = path.read_text(encoding="utf-8")
        if path.with_suffix(".sha256").read_text(encoding="ascii") == digest(identity, data):
            return replay(data, environment, settings, seed)
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        return None
    return None
