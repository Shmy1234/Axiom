import json
import math
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

import numpy as np

from axiom.dashboard.validation import (
    filename,
    mapping,
    number,
    validate_record,
    validate_report_settings,
)
from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    HollingII,
    HollingIII,
    Law,
    Logistic,
    LotkaVolterra,
    Observation,
    PredatorPreyExperiment,
    PredatorPreyObservation,
    Richards,
    growth_trajectory,
    predator_prey_trajectory,
)
from axiom.hypotheses import (
    DomainExperiment,
    DomainObservation,
    growth_library,
    predator_prey_library,
)
from axiom.hypotheses.fitting import Data, fit_candidate, observed_vector
from axiom.hypotheses.library import Candidate

_LAWS: dict[str, type[Law]] = {
    "logistic": Logistic,
    "gompertz": Gompertz,
    "richards": Richards,
    "lotka_volterra": LotkaVolterra,
    "holling_ii": HollingII,
    "holling_iii": HollingIII,
}
_CURVE_POINTS = 60


def truth_curve(law: Law, experiment: dict[str, Any]) -> dict[str, list[float]]:
    end = max(experiment["times"])
    times = np.linspace(end / _CURVE_POINTS, end, _CURVE_POINTS)
    if isinstance(law, Logistic | Gompertz | Richards):
        values = growth_trajectory(law, experiment["n0"], times)
        return {"times": times.tolist(), "values": values.tolist()}
    prey, predator = predator_prey_trajectory(
        law, experiment["prey0"], experiment["predator0"], tuple(times.tolist())
    )
    return {"times": times.tolist(), "prey": prey.tolist(), "predator": predator.tolist()}


def _measurement(step: dict[str, Any]) -> tuple[DomainExperiment, DomainObservation]:
    experiment, sample = step["experiment"], step["observation"]
    times, cost = tuple(experiment["times"]), sample["cost"]
    if "n0" in experiment:
        return GrowthExperiment(experiment["n0"], times), Observation(tuple(sample["values"]), cost)
    return (
        PredatorPreyExperiment(experiment["prey0"], experiment["predator0"], times),
        PredatorPreyObservation(tuple(sample["prey"]), tuple(sample["predator"]), cost),
    )


def _fits(step: dict[str, Any], candidates: tuple[Candidate, ...], data: Data) -> dict[str, Any]:
    if not candidates:
        return {}
    observed = observed_vector(data)
    curves = {}
    for candidate in candidates:
        try:
            law, residual = fit_candidate(candidate, data, observed)
            if math.isfinite(residual):
                curve = truth_curve(law, step["experiment"])
                if all(np.all(np.isfinite(series)) for series in curve.values()):
                    curves[candidate.name] = {
                        "curve": curve,
                        "parameters": asdict(law),
                        "log_rss": residual,
                    }
        except (ArithmeticError, ValueError):
            continue
    return curves


def _steps(law: Law, domain: str, record: dict[str, Any]) -> list[dict[str, Any]]:
    library = {"growth": growth_library, "predator_prey": predator_prey_library}.get(domain)
    names = record["settings"]["library"]
    candidates = tuple(c for c in library().candidates if c.name in names) if library else ()
    data: list[tuple[DomainExperiment, DomainObservation]] = []
    steps = []
    for step in record["steps"]:
        if candidates:
            data.append(_measurement(step))
        steps.append(
            step
            | {
                "truth": truth_curve(law, step["experiment"]),
                "fits": _fits(step, candidates, data),
            }
        )
    return steps


def _law(entry: dict[str, Any], path: str) -> Law:
    truth = entry.get("truth")
    if not isinstance(truth, str) or truth not in _LAWS:
        raise ValueError(f"{path}.truth must name a supported law")
    constructor = _LAWS[truth]
    parameters = mapping(entry.get("truth_parameters"), f"{path}.truth_parameters")
    expected = {field.name for field in fields(constructor)}
    if parameters.keys() != expected:
        names = ", ".join(sorted(expected))
        raise ValueError(f"{path}.truth_parameters for {truth} must contain exactly {names}")
    for name, value in parameters.items():
        if number(value, f"{path}.truth_parameters.{name}") <= 0:
            raise ValueError(f"{path}.truth_parameters.{name} must be positive")
    law = constructor(**parameters)
    domain = "growth" if isinstance(law, Logistic | Gompertz | Richards) else "predator_prey"
    if entry.get("domain") != domain:
        raise ValueError(f"{path}.domain for {truth} must be {domain}")
    return law


def _episode(run: Path, entry: dict[str, Any], index: int) -> dict[str, Any]:
    path = f"report.json episodes[{index}]"
    name = filename(entry.get("file"), path)
    law = _law(entry, path)
    source = run / "episodes" / name
    try:
        record = mapping(json.loads(source.read_text(encoding="utf-8")), name)
    except json.JSONDecodeError as error:
        raise ValueError(f"{name}: {error}") from error
    validate_record(record, name, entry["domain"])
    return entry | {
        "library": record["settings"]["library"],
        "threshold": record["settings"]["threshold"],
        "decision": record["decision"],
        "steps": _steps(law, entry["domain"], record),
    }


def load_run(run: Path) -> dict[str, Any]:
    report: dict[str, Any] = json.loads((run / "report.json").read_text(encoding="utf-8"))
    if not isinstance(report, dict) or not isinstance(report.get("episodes"), list):
        raise ValueError("report.json must contain an episodes list")
    validate_report_settings(report.get("settings", {}))
    entries = report["episodes"]
    if not all(isinstance(entry, dict) for entry in entries):
        raise ValueError("report.json episode entries must be objects")
    episodes = [_episode(run, entry, index) for index, entry in enumerate(entries)]
    return report | {"episodes": episodes}
