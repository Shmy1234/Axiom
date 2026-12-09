import numpy as np
import numpy.typing as npt

from axiom.envs import (
    GrowthExperiment,
    Observation,
    PredatorPreyExperiment,
    PredatorPreyObservation,
)

DomainExperiment = GrowthExperiment | PredatorPreyExperiment
DomainObservation = Observation | PredatorPreyObservation


def observed_log(observation: DomainObservation) -> npt.NDArray[np.float64]:
    if isinstance(observation, PredatorPreyObservation):
        return np.asarray(np.log(np.asarray(observation.prey + observation.predator)))
    return np.asarray(np.log(np.asarray(observation.values)))
