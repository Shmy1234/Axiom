import math
from collections.abc import Sequence

from scipy.stats import norm, t

_CONFIDENCE = 0.975


def wilson_interval(successes: int, trials: int) -> tuple[float, float]:
    if trials < 1 or not 0 <= successes <= trials:
        raise ValueError("successes must be within [0, trials] and trials >= 1")
    z = float(norm.ppf(_CONFIDENCE))
    share = successes / trials
    scale = 1.0 + z * z / trials
    centre = (share + z * z / (2.0 * trials)) / scale
    half = z * math.sqrt(share * (1.0 - share) / trials + z * z / (4.0 * trials * trials)) / scale
    low = 0.0 if successes == 0 else max(0.0, centre - half)
    high = 1.0 if successes == trials else min(1.0, centre + half)
    return low, high


def mean_interval(values: Sequence[float]) -> tuple[float, float, float]:
    count = len(values)
    if count < 2:
        raise ValueError("need at least two values")
    mean = math.fsum(values) / count
    spread = math.sqrt(math.fsum((v - mean) ** 2 for v in values) / (count - 1))
    half = float(t.ppf(_CONFIDENCE, count - 1)) * spread / math.sqrt(count)
    return mean, mean - half, mean + half
