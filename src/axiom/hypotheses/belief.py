import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from axiom.envs import Law


@dataclass(frozen=True, slots=True)
class Belief:
    posterior: Mapping[str, float]
    laws: Mapping[str, Law]

    def __post_init__(self) -> None:
        object.__setattr__(self, "posterior", MappingProxyType(dict(self.posterior)))
        object.__setattr__(self, "laws", MappingProxyType(dict(self.laws)))


def decide(belief: Belief, threshold: float = 0.95) -> str | None:
    if not belief.posterior:
        return None
    name = max(belief.posterior, key=lambda k: belief.posterior[k])
    return name if belief.posterior[name] >= threshold else None


def bic_posterior(
    residuals: Mapping[str, float],
    parameter_counts: Mapping[str, int],
    values: int,
    noise_std: float,
) -> dict[str, float]:
    log_weights = {
        name: -rss / (2.0 * noise_std**2) - 0.5 * parameter_counts[name] * math.log(values)
        for name, rss in residuals.items()
    }
    top = max(log_weights.values())
    raw = {name: math.exp(w - top) for name, w in log_weights.items()}
    total = sum(raw.values())
    return {name: w / total for name, w in raw.items()}
