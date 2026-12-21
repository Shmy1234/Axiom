import json
import math
import sys
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import process_time

import numpy as np

from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    Logistic,
    Observation,
    Richards,
    growth_trajectory,
)
from axiom.envs.contract import LogNoise, measurement_cost
from axiom.hypotheses import growth_library
from axiom.hypotheses.belief import bic_posterior, fit_is_adequate
from axiom.hypotheses.fitting import fit_candidate, observed_vector

FAMILIES = ("logistic", "gompertz", "richards", "monomolecular")
DESIGN = GrowthExperiment(10, tuple(range(1, 21)))
SD = 0.3
Key = tuple[str, int]
Choices = tuple[str | None, ...]


@dataclass(frozen=True)
class Evidence:
    logistic: float
    gompertz: float
    within: float

    def posterior(self) -> dict[str, float]:
        rss = {"logistic": self.logistic, "gompertz": self.gompertz}
        if not all(map(math.isfinite, (*rss.values(), self.within))) or not (
            0 <= self.within <= min(rss.values()) + 1e-10
        ):
            raise ValueError("invalid fit")
        return bic_posterior(rss, dict.fromkeys(rss, 2), 100, SD)


def decisions(evidence: Evidence) -> Choices:
    weights = evidence.posterior()
    top = max(weights, key=weights.__getitem__)
    raw = top if weights[top] >= 0.95 else None
    best = min(evidence.logistic, evidence.gompertz)
    current = fit_is_adequate(best, 100, SD)
    means = fit_is_adequate(best - evidence.within, 20, SD)
    return raw, raw if current else None, raw if means else None


def manifest() -> list[Key]:
    return [
        (family, 40000000000 + 100 * i + j) for i, family in enumerate(FAMILIES) for j in range(100)
    ]


def observations(family: str, seed: int) -> list[tuple[GrowthExperiment, Observation]]:
    rng = np.random.default_rng(seed)
    rate, capacity = float(rng.uniform(0.12, 0.6)), float(rng.uniform(300, 900))
    times = np.asarray(DESIGN.times)
    if family == "monomolecular":
        truth = capacity + (DESIGN.n0 - capacity) * np.exp(-rate * times)
    else:
        laws: dict[str, Logistic | Gompertz | Richards] = {
            "logistic": Logistic(rate, capacity),
            "gompertz": Gompertz(rate, capacity),
            "richards": Richards(rate, capacity, float(rng.uniform(0.2, 2.5))),
        }
        truth = growth_trajectory(laws[family], DESIGN.n0, times)
    noise = LogNoise(SD, seed + 10000)
    return [
        (DESIGN, Observation(tuple(map(float, noise.apply(truth))), measurement_cost(20)))
        for _ in range(5)
    ]


def measure(family: str, seed: int) -> Evidence:
    data = observations(family, seed)
    y = observed_vector(data)
    fits = {c.name: fit_candidate(c, data, y)[1] for c in growth_library().candidates}
    matrix = y.reshape(5, 20)
    within = float(np.sum((matrix - matrix.mean(axis=0)) ** 2))
    return Evidence(fits["logistic"], fits["gompertz"], within)


@dataclass(frozen=True)
class Trial:
    family: str
    seed: int
    evidence: Evidence | None
    choices: Choices
    cpu: float
    error: str = ""


def run(key: Key) -> Trial:
    start = process_time()
    try:
        evidence = measure(*key)
        choices = decisions(evidence)
    except (ArithmeticError, ValueError, RuntimeError, KeyError, np.linalg.LinAlgError) as exc:
        return Trial(*key, None, (None,) * 3, process_time() - start, type(exc).__name__)
    return Trial(*key, evidence, choices, process_time() - start)


def read(path: Path, keys: list[Key]) -> list[Trial]:
    rows = []
    for line in path.read_text().splitlines():
        obj = json.loads(line)
        if obj["evidence"] is not None:
            obj["evidence"] = Evidence(**obj["evidence"])
        obj["choices"] = tuple(obj["choices"])
        row = Trial(**obj)
        expected = decisions(row.evidence) if row.evidence else (None,) * 3
        if (
            row.choices != expected
            or bool(row.error) != (row.evidence is None)
            or not math.isfinite(row.cpu)
            or row.cpu < 0
        ):
            raise ValueError("inconsistent checkpoint")
        rows.append(row)
    if [(r.family, r.seed) for r in rows] != keys[: len(rows)]:
        raise ValueError("manifest mismatch")
    return rows


def write_checkpoint(path: Path, rows: list[Trial]) -> None:
    with ExitStack() as cleanup:
        with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as pending:
            temp = Path(pending.name)
            cleanup.callback(temp.unlink, missing_ok=True)
            for row in rows:
                json.dump(asdict(row), pending, allow_nan=False)
                pending.write("\n")
        temp.replace(path)
        cleanup.pop_all()


def resume(path: Path, keys: list[Key]) -> list[Trial]:
    rows = read(path, keys) if path.exists() else []
    for key in keys[len(rows) :]:
        rows.append(run(key))
        write_checkpoint(path, rows)
    return rows


if __name__ == "__main__":
    resume(Path(sys.argv[1]), manifest())
