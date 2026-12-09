from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from axiom.envs import (
    Gompertz,
    GrowthLaw,
    HollingII,
    HollingIII,
    Law,
    Logistic,
    LotkaVolterra,
    PopulationGrowth,
    PredatorPrey,
    PredatorPreyLaw,
    Richards,
)
from axiom.hypotheses import Library, growth_library, predator_prey_library

Environment = PopulationGrowth | PredatorPrey
Range = tuple[float, float]

_RATE: Range = (0.3, 1.5)
_CAPACITY: Range = (50.0, 500.0)
_PREY_GROWTH: Range = (0.5, 1.5)
_PREDATOR_DEATH: Range = (0.3, 1.0)
_HANDLING: Range = (0.3, 1.0)
_SHAPE: Range = (3.0, 5.0)
_PREDATION_II: Range = (0.02, 0.08)
_CONVERSION_II: Range = (0.01, 0.04)
_PREDATION_III: Range = (0.001, 0.004)
_CONVERSION_III: Range = (0.0005, 0.002)


@dataclass(frozen=True)
class LawSpec:
    name: str
    ranges: tuple[Range, ...]
    make: Callable[[Sequence[float]], Law]


@dataclass(frozen=True)
class DomainSpec:
    name: str
    library: Callable[[], Library]
    environment: Callable[[Law, float, float, int], Environment]
    development: tuple[LawSpec, ...]
    held_out: tuple[LawSpec, ...]


@dataclass(frozen=True)
class Streams:
    truth: int
    noise: int
    pool: int
    selector: int


def _growth_environment(law: Law, noise_std: float, budget: float, seed: int) -> Environment:
    assert isinstance(law, GrowthLaw)
    return PopulationGrowth(law, noise_std, budget, seed)


def _predator_prey_environment(law: Law, noise_std: float, budget: float, seed: int) -> Environment:
    assert isinstance(law, PredatorPreyLaw)
    return PredatorPrey(law, noise_std, budget, seed)


GROWTH = DomainSpec(
    "growth",
    growth_library,
    _growth_environment,
    (
        LawSpec("logistic", (_RATE, _CAPACITY), lambda p: Logistic(*p)),
        LawSpec("gompertz", (_RATE, _CAPACITY), lambda p: Gompertz(*p)),
    ),
    (LawSpec("richards", (_RATE, _CAPACITY, _SHAPE), lambda p: Richards(*p)),),
)

PREDATOR_PREY = DomainSpec(
    "predator_prey",
    predator_prey_library,
    _predator_prey_environment,
    (
        LawSpec(
            "lotka_volterra",
            (_PREY_GROWTH, _PREDATION_II, _CONVERSION_II, _PREDATOR_DEATH),
            lambda p: LotkaVolterra(*p),
        ),
        LawSpec(
            "holling_ii",
            (_PREY_GROWTH, _PREDATION_II, _CONVERSION_II, _PREDATOR_DEATH, _HANDLING),
            lambda p: HollingII(*p),
        ),
    ),
    (
        LawSpec(
            "holling_iii",
            (_PREY_GROWTH, _PREDATION_III, _CONVERSION_III, _PREDATOR_DEATH, _HANDLING),
            lambda p: HollingIII(*p),
        ),
    ),
)


def episode_streams(domain_index: int, law_index: int, seed: int) -> Streams:
    children = np.random.SeedSequence([seed, domain_index, law_index]).spawn(4)
    truth, noise, pool, selector = (int(c.generate_state(1)[0]) for c in children)
    return Streams(truth, noise, pool, selector)


def truth_law(spec: LawSpec, seed: int) -> Law:
    rng = np.random.default_rng(seed)
    return spec.make([float(rng.uniform(low, high)) for low, high in spec.ranges])
