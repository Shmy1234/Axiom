import math
from dataclasses import replace

import numpy as np

from axiom.envs import (
    GrowthExperiment,
    PopulationGrowth,
    PredatorPrey,
    PredatorPreyExperiment,
)
from axiom.envs.contract import (
    GROWTH_INITIAL_HIGH,
    INITIAL_LOW,
    PREDATOR_PREY_INITIAL_HIGH,
    measurement_cost,
)
from axiom.eval.model import Episode, EpisodeSettings, Step
from axiom.hypotheses import (
    Belief,
    DomainExperiment,
    DomainObservation,
    decide,
    fit,
)
from axiom.select import RobustSelector, Selector

_BUDGET_TOLERANCE = 1e-9


def _log_uniform(rng: np.random.Generator, high: float, size: int) -> list[float]:
    return [float(v) for v in np.exp(rng.uniform(math.log(INITIAL_LOW), math.log(high), size))]


def draw_pool(
    environment: PopulationGrowth | PredatorPrey,
    settings: EpisodeSettings,
    rng: np.random.Generator,
) -> list[DomainExperiment]:
    size = settings.pool_size
    if isinstance(environment, PopulationGrowth):
        starts = _log_uniform(rng, GROWTH_INITIAL_HIGH, size)
        return [GrowthExperiment(n0, settings.times) for n0 in starts]
    prey = _log_uniform(rng, PREDATOR_PREY_INITIAL_HIGH, size)
    predators = _log_uniform(rng, PREDATOR_PREY_INITIAL_HIGH, size)
    return [
        PredatorPreyExperiment(x, y, settings.times) for x, y in zip(prey, predators, strict=True)
    ]


def _run(
    environment: PopulationGrowth | PredatorPrey, experiment: DomainExperiment
) -> DomainObservation:
    if isinstance(environment, PopulationGrowth) and isinstance(experiment, GrowthExperiment):
        return environment.run(experiment)
    if isinstance(environment, PredatorPrey) and isinstance(experiment, PredatorPreyExperiment):
        return environment.run(experiment)
    raise TypeError("experiment does not match the environment")


def run_episode(
    environment: PopulationGrowth | PredatorPrey,
    selector: Selector,
    settings: EpisodeSettings,
    seed: int,
) -> Episode:
    rng = np.random.default_rng(seed)
    cost = measurement_cost(len(settings.times))
    belief: Belief = fit(settings.library, [], settings.noise_std)
    data: list[tuple[DomainExperiment, DomainObservation]] = []
    steps: list[Step] = []
    spent = 0.0
    while (
        isinstance(selector, RobustSelector)
        or environment.remaining_budget >= cost - _BUDGET_TOLERANCE
    ):
        pool = draw_pool(environment, settings, rng)
        if isinstance(selector, RobustSelector):
            pool = selector.affordable(pool, environment.remaining_budget)
            if not pool:
                break
        chosen = pool[selector.choose(pool, belief, [e for e, _ in data])]
        observation = _run(environment, chosen)
        data.append((chosen, observation))
        belief = fit(settings.library, data, settings.noise_std)
        if isinstance(selector, RobustSelector):
            belief = replace(belief, adequate=selector.screen(belief, data, settings.noise_std))
        spent += observation.cost
        steps.append(Step(chosen, observation, spent, belief.posterior, belief.adequate))
    return Episode(tuple(steps), decide(belief, settings.threshold), settings, seed)
