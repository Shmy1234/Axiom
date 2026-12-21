import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import numpy.typing as npt
from scipy.stats import chi2

from axiom.envs import GrowthExperiment, Observation
from axiom.eval.rejection import Trial, read
from axiom.hypotheses import decide, fit, growth_library, predict_log


def reconstruct(row: Trial) -> npt.NDArray[np.float64]:
    rng = np.random.default_rng(row.seed)
    r, k = rng.uniform(0.12, 0.6), rng.uniform(300, 900)
    decay = np.exp(-r * np.arange(1, 21))
    if row.family == "gompertz":
        curve = k * np.exp(np.log(10 / k) * decay)
    elif row.family == "monomolecular":
        curve = k + (10 - k) * decay
    else:
        shape = rng.uniform(0.2, 2.5) if row.family == "richards" else 1.0
        curve = k / (1 + ((k / 10) ** shape - 1) * decay) ** (1 / shape)
    return np.asarray(
        np.log(curve) + np.random.default_rng(row.seed + 10000).normal(0, 0.3, (5, 20))
    )


def audit_trial(row: Trial) -> None:
    if row.evidence is None:
        raise ValueError("missing fit")
    y = reconstruct(row)
    design = GrowthExperiment(10, tuple(range(1, 21)))
    data = [(design, Observation(tuple(np.exp(v)), 3.0)) for v in y]
    belief = fit(growth_library(), data, 0.3)
    predictions = [predict_log(belief.laws[name], design) for name in ("logistic", "gompertz")]
    rss = [np.sum((y - p) ** 2) for p in predictions]
    within = np.var(y, axis=0).sum() * 5
    e = row.evidence
    if not np.allclose([*rss, within], [e.logistic, e.gompertz, e.within], rtol=1e-7, atol=1e-9):
        raise ValueError(f"fit mismatch {row.seed}")
    statistic = min(np.sum((y.mean(axis=0) - p) ** 2) for p in predictions) * 5 / 0.09
    raw = decide(replace(belief, adequate=True))
    if row.choices != (raw, decide(belief), raw if chi2.sf(statistic, 20) >= 0.01 else None):
        raise ValueError(f"decision mismatch {row.seed}")


def audit(path: Path) -> None:
    families = ("logistic", "gompertz", "richards", "monomolecular")
    keys = [(families[i // 100], 40000000000 + i) for i in range(400)]
    rows = read(path, keys)
    if len(rows) != 400:
        raise ValueError("incomplete manifest")
    for row in rows:
        audit_trial(row)
    print("Verified all 400 paired trials")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
