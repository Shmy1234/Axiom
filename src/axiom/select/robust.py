from collections import defaultdict
from collections.abc import Sequence
from dataclasses import replace
from math import dist, sqrt

import numpy as np
from scipy.stats import norm

from axiom.envs.contract import measurement_cost
from axiom.hypotheses import Belief, DomainExperiment, DomainObservation, predict_logs
from axiom.hypotheses.data import observed_log
from axiom.select.protocol import require_candidates
from axiom.select.residual import _coordinates


def price(e: DomainExperiment) -> float:
    return measurement_cost(len(e.times))


class RobustSelector:
    def affordable(self, pool: Sequence[DomainExperiment], budget: float) -> list[DomainExperiment]:
        options = []
        for e in pool:
            options.append(e)
            if len(e.times) > 1:
                options.append(replace(e, times=e.times[::2]))
        return [e for e in options if price(e) <= budget + 1e-9]

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        require_candidates(candidates)
        predictions = [predict_logs(law, candidates) for law in belief.laws.values()]
        scores = []
        for i, e in enumerate(candidates):
            novelty = min((dist(_coordinates(e), _coordinates(h)) for h in history), default=1.0)
            spread = (
                float(np.var([p[i] for p in predictions], axis=0).sum()) if predictions else 0.0
            )
            scores.append((novelty + spread) / price(e))
        return int(np.argmax(scores))

    def screen(
        self,
        belief: Belief,
        data: Sequence[tuple[DomainExperiment, DomainObservation]],
        noise: float,
    ) -> bool:
        if not belief.adequate or not belief.posterior or not data:
            return False
        leader = max(belief.posterior, key=lambda name: belief.posterior[name])
        predictions = predict_logs(belief.laws[leader], [e for e, _ in data])
        for name, law in belief.laws.items():
            if name == leader:
                continue
            rival = predict_logs(law, [e for e, _ in data])
            margins = []
            for (_, obs), best, other in zip(data, predictions, rival, strict=True):
                actual = observed_log(obs)
                margins.append(float(np.sum((actual - other) ** 2 - (actual - best) ** 2)))
            if sum(margins) - max(margins) <= 0:
                return False
        groups: dict[tuple[int, float], list[float]] = defaultdict(list)
        for (e, observation), prediction in zip(data, predictions, strict=True):
            for i, error in enumerate((observed_log(observation) - prediction) / noise):
                series, index = divmod(i, len(e.times))
                groups[series, e.times[index]].append(float(error))
        limit = float(norm.isf(0.01 / (2 * len(groups))))
        return all(abs(sum(g)) <= limit * sqrt(len(g)) for g in groups.values())
