import itertools
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from axiom.envs import Law
from axiom.hypotheses.data import DomainExperiment

Bounds = tuple[tuple[float, float], ...]
Predictor = Callable[[npt.NDArray[np.float64], Sequence[DomainExperiment]], npt.NDArray[np.float64]]


@dataclass(frozen=True)
class Candidate:
    name: str
    bounds: Bounds
    starts: tuple[tuple[float, ...], ...]
    build: Callable[[Sequence[float]], Law]
    predict: Predictor

    @property
    def parameter_count(self) -> int:
        return len(self.bounds)


@dataclass(frozen=True)
class Library:
    candidates: tuple[Candidate, ...]

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(c.name for c in self.candidates)


def grid_starts(bounds: Bounds, levels: Sequence[float]) -> tuple[tuple[float, ...], ...]:
    axes = [
        [float(np.exp(np.log(lo) + level * (np.log(hi) - np.log(lo)))) for level in levels]
        for lo, hi in bounds
    ]
    return tuple(itertools.product(*axes))
