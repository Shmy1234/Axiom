from dataclasses import dataclass

from axiom.envs.contract import PositiveParameters


@dataclass(frozen=True, slots=True)
class Logistic(PositiveParameters):
    rate: float
    capacity: float


@dataclass(frozen=True, slots=True)
class Gompertz(PositiveParameters):
    rate: float
    capacity: float


@dataclass(frozen=True, slots=True)
class Richards(PositiveParameters):
    rate: float
    capacity: float
    shape: float


@dataclass(frozen=True, slots=True)
class LotkaVolterra(PositiveParameters):
    prey_growth: float
    predation: float
    conversion: float
    predator_death: float


@dataclass(frozen=True, slots=True)
class HollingII(PositiveParameters):
    prey_growth: float
    predation: float
    conversion: float
    predator_death: float
    handling: float


@dataclass(frozen=True, slots=True)
class HollingIII(PositiveParameters):
    prey_growth: float
    predation: float
    conversion: float
    predator_death: float
    handling: float


GrowthLaw = Logistic | Gompertz | Richards
PredatorPreyLaw = LotkaVolterra | HollingII | HollingIII
Law = GrowthLaw | PredatorPreyLaw


@dataclass(frozen=True, slots=True)
class GrowthExperiment:
    n0: float
    times: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class PredatorPreyExperiment:
    prey0: float
    predator0: float
    times: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class PredatorPreyObservation:
    prey: tuple[float, ...]
    predator: tuple[float, ...]
    cost: float
