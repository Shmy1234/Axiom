import math
from collections.abc import Sequence

import numpy as np

from axiom.envs import GrowthExperiment
from axiom.envs.contract import GROWTH_INITIAL_HIGH, INITIAL_LOW, PREDATOR_PREY_INITIAL_HIGH
from axiom.hypotheses import Belief, DomainExperiment
from axiom.select.protocol import require_candidates


def _unit_log(value: float, high: float) -> float:
    return math.log(value / INITIAL_LOW) / math.log(high / INITIAL_LOW)


def design_point(experiment: DomainExperiment) -> tuple[float, ...]:
    if isinstance(experiment, GrowthExperiment):
        return (_unit_log(experiment.n0, GROWTH_INITIAL_HIGH),)
    return (
        _unit_log(experiment.prey0, PREDATOR_PREY_INITIAL_HIGH),
        _unit_log(experiment.predator0, PREDATOR_PREY_INITIAL_HIGH),
    )


class SpaceFillingSelector:
    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        require_candidates(candidates)
        points = np.array([design_point(c) for c in candidates])
        if not history:
            centre = np.full(points.shape[1], 0.5)
            return int(np.argmin(np.linalg.norm(points - centre, axis=1)))
        done = np.array([design_point(h) for h in history])
        gaps = np.linalg.norm(points[:, None, :] - done[None, :, :], axis=2).min(axis=1)
        return int(np.argmax(gaps))
