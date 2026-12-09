from collections.abc import Sequence
from dataclasses import astuple
from typing import TypeVar

import numpy as np
import numpy.typing as npt

from axiom.envs import (
    GrowthExperiment,
    GrowthLaw,
    Law,
    PredatorPreyExperiment,
    PredatorPreyLaw,
    growth_trajectory,
    log_trajectories,
)
from axiom.hypotheses.data import DomainExperiment

Array = npt.NDArray[np.float64]
Experiment = TypeVar("Experiment", GrowthExperiment, PredatorPreyExperiment)
_RTOL = 1e-8


def _growth_logs(law: GrowthLaw, experiment: GrowthExperiment) -> Array:
    return np.asarray(np.log(growth_trajectory(law, experiment.n0, np.asarray(experiment.times))))


def _predator_prey_logs(
    law: PredatorPreyLaw, experiments: Sequence[PredatorPreyExperiment]
) -> list[Array]:
    results: list[Array | None] = [None] * len(experiments)
    groups: dict[tuple[float, ...], list[int]] = {}
    for index, e in enumerate(experiments):
        groups.setdefault(e.times, []).append(index)
    params = np.array([astuple(law)])
    for times, indices in groups.items():
        initial = np.array([[experiments[i].prey0, experiments[i].predator0] for i in indices])
        logs = log_trajectories(type(law), params, initial, times, rtol=_RTOL)
        for row, index in enumerate(indices):
            results[index] = np.concatenate([logs[0, row, :, 0], logs[0, row, :, 1]])
    return [r for r in results if r is not None]


def _only(experiments: Sequence[DomainExperiment], kind: type[Experiment]) -> list[Experiment]:
    runs: list[Experiment] = [e for e in experiments if isinstance(e, kind)]
    if len(runs) != len(experiments):
        raise TypeError("experiments do not belong to the law's domain")
    return runs


def predict_logs(law: Law, experiments: Sequence[DomainExperiment]) -> list[Array]:
    if isinstance(law, GrowthLaw):
        return [_growth_logs(law, e) for e in _only(experiments, GrowthExperiment)]
    if isinstance(law, PredatorPreyLaw):
        return _predator_prey_logs(law, _only(experiments, PredatorPreyExperiment))
    raise TypeError(f"unsupported law {law!r}")


def predict_log(law: Law, experiment: DomainExperiment) -> Array:
    return predict_logs(law, [experiment])[0]
