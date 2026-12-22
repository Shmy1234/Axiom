import json
import math
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from axiom.dashboard.validation import (
    filename,
    mapping,
    number,
    plottable,
    validate_picker,
    validate_record,
    validate_report,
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


def truth_curve(
    law: Law, experiment: dict[str, Any], path: str = "experiment"
) -> dict[str, list[float]]:
    end = max(experiment["times"])
    times = np.linspace(end / _CURVE_POINTS, end, _CURVE_POINTS)
    if not (
        np.isfinite(times).all()
        and times[0] > 0
        and (times[1:] > times[:-1]).all()
        and times[-1] == end
    ):
        raise ValueError(f"{path}.times cannot resolve the curve grid")
    return _trajectory(law, experiment, times)


def _trajectory(
    law: Law, experiment: dict[str, Any], times: npt.NDArray[np.float64]
) -> dict[str, list[float]]:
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


def _fits(
    experiment: dict[str, Any], candidates: tuple[Candidate, ...], data: Data, times: list[float]
) -> dict[str, Any]:
    if not candidates:
        return {}
    grid = np.asarray(times)
    observed = observed_vector(data)
    curves = {}
    for candidate in candidates:
        try:
            law, residual = fit_candidate(candidate, data, observed)
            if math.isfinite(residual):
                curve = _trajectory(law, experiment, grid)
                if all(np.all(np.isfinite(series)) for series in curve.values()):
                    curves[candidate.name] = {
                        "curve": curve,
                        "parameters": asdict(law),
                        "log_rss": residual,
                    }
        except (ArithmeticError, ValueError):
            continue
    return curves


def _checked_truth(law: Law, experiment: dict[str, Any], path: str) -> dict[str, list[float]]:
    parameters = f"{path} with report.json truth_parameters"
    if isinstance(law, Richards):
        try:
            fraction = (experiment["n0"] / law.capacity) ** law.shape
        except OverflowError as error:
            raise ValueError(
                f"{parameters}.shape and capacity overflow the initial fraction"
            ) from error
        if not (fraction > 0 and all(map(math.isfinite, (fraction, 1 / fraction, 1 / law.shape)))):
            raise ValueError(f"{parameters}.shape and capacity cannot represent the curve")
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            curve = truth_curve(law, experiment, f"{path}.experiment")
    except FloatingPointError as error:
        raise ValueError(f"{parameters} cannot represent the truth curve") from error
    if not all(plottable(value) for series in curve.values() for value in series):
        raise ValueError(f"{parameters} must produce positive, plottable values")
    return curve


def _steps(law: Law, domain: str, record: dict[str, Any], name: str) -> list[dict[str, Any]]:
    library = {"growth": growth_library, "predator_prey": predator_prey_library}.get(domain)
    names = record["settings"]["library"]
    candidates = tuple(c for c in library().candidates if c.name in names) if library else ()
    data: list[tuple[DomainExperiment, DomainObservation]] = []
    steps = []
    for index, step in enumerate(record["steps"]):
        if candidates:
            data.append(_measurement(step))
        experiment = step["experiment"]
        truth = _checked_truth(law, experiment, f"{name}.steps[{index}]")
        fits = _fits(experiment, candidates, data, truth["times"])
        steps.append(step | {"truth": truth, "fits": fits})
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


def _episode(run: Path, entry: dict[str, Any], index: int, budget: float) -> dict[str, Any]:
    path = f"report.json episodes[{index}]"
    name = filename(entry.get("file"), path)
    law = _law(entry, path)
    validate_picker(entry, path)
    source = run / "episodes" / name
    try:
        record = mapping(json.loads(source.read_text(encoding="utf-8")), name)
    except json.JSONDecodeError as error:
        raise ValueError(f"{name}: {error}") from error
    validate_record(record, name, entry["domain"], budget)
    return entry | {
        "library": record["settings"]["library"],
        "threshold": record["settings"]["threshold"],
        "decision": record["decision"],
        "steps": _steps(law, entry["domain"], record, name),
    }


def load_run(run: Path) -> dict[str, Any]:
    report: dict[str, Any] = json.loads((run / "report.json").read_text(encoding="utf-8"))
    if not isinstance(report, dict) or not isinstance(report.get("episodes"), list):
        raise ValueError("report.json must contain an episodes list")
    budget = validate_report(report)
    entries = report["episodes"]
    if not all(isinstance(entry, dict) for entry in entries):
        raise ValueError("report.json episode entries must be objects")
    episodes = [_episode(run, entry, index, budget) for index, entry in enumerate(entries)]
    return report | {"episodes": episodes}
