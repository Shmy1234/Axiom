import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from scipy.stats import chi2

from axiom.envs import Law

FIT_SCREEN_LEVEL = 0.99


@dataclass(frozen=True, slots=True)
class Belief:
    posterior: Mapping[str, float]
    laws: Mapping[str, Law]
    adequate: bool = True
    residuals: tuple[float, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "posterior", MappingProxyType(dict(self.posterior)))
        object.__setattr__(self, "laws", MappingProxyType(dict(self.laws)))


def decide(belief: Belief, threshold: float = 0.95) -> str | None:
    if not belief.posterior:
        return None
    if not belief.adequate:
        return None
    name = max(belief.posterior, key=lambda k: belief.posterior[k])
    return name if belief.posterior[name] >= threshold else None


def fit_is_adequate(best_rss: float, values: int, noise_std: float) -> bool:
    return best_rss / noise_std**2 <= float(chi2.ppf(FIT_SCREEN_LEVEL, values))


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
