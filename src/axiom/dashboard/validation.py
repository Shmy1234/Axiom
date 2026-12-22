import math
import sys
from itertools import pairwise
from pathlib import PureWindowsPath
from typing import Any

from axiom.envs.contract import (
    GROWTH_INITIAL_HIGH,
    INITIAL_LOW,
    PREDATOR_PREY_INITIAL_HIGH,
    measurement_cost,
    require_non_negative,
    validate_initial,
    validate_times,
)

_MAX_SAFE_INTEGER = (1 << sys.float_info.mant_dig) - 1
_BUDGET_TOLERANCE = 1e-9
_COMPARISON_SELECTORS = (
    "random",
    "space_filling",
    "query_by_committee",
    "expected_information_gain",
    "residual",
    "robust",
)


def filename(value: object, path: str) -> str:
    if (
        not isinstance(value, str)
        or PureWindowsPath(value).is_reserved()
        or PureWindowsPath(value).name != value
        or PureWindowsPath(value).suffix.lower() != ".json"
        or any(c in '<>:"|?*' or ord(c) < 32 for c in value)
    ):
        raise ValueError(f"{path}.file must be a JSON filename inside episodes")
    return value


def mapping(value: object, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be an object")
    return value


def number(value: object, path: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, int | float)
        or not -sys.float_info.max <= value <= sys.float_info.max
    ):
        raise ValueError(f"{path} must be a finite number")
    if isinstance(value, int) and abs(value) > _MAX_SAFE_INTEGER:
        raise ValueError(f"{path} must be a safe integer for the viewer")
    return value


def _probability(value: object, path: str) -> float:
    weight = number(value, path)
    if not 0 <= weight <= 1:
        raise ValueError(f"{path} must be between 0 and 1")
    return weight


def _nonnegative(value: object, path: str) -> float:
    result = number(value, path)
    require_non_negative(path, result)
    return result


def _text(record: dict[str, Any], path: str, *keys: str) -> None:
    for key in keys:
        value = record.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path}.{key} must be nonempty text")


def _count(value: object, path: str) -> None:
    if type(value) is not int:
        raise ValueError(f"{path} must be an integer")
    _nonnegative(value, path)


def validate_picker(entry: dict[str, Any], path: str) -> None:
    _text(entry, path, "selector", "truth_kind")
    _count(entry.get("seed"), f"{path}.seed")


def _rows(value: object, key: str) -> None:
    path = f"report.json {key}"
    if not isinstance(value, list):
        raise ValueError(f"{path} must be a list")
    for index, item in enumerate(value):
        location = f"{path}[{index}]"
        row = mapping(item, location)
        _text(row, location, "domain", "selector")
        if key == "rows":
            _text(row, location, "truth_kind")
            _count(row.get("episodes"), f"{location}.episodes")
            _count(row.get("correct"), f"{location}.correct")
            _nonnegative(row.get("budget"), f"{location}.budget")
            for field in ("rate", "ci_low", "ci_high"):
                _probability(row.get(field), f"{location}.{field}")
        else:
            _count(row.get("identified"), f"{location}.identified")
            for field in ("mean", "ci_low", "ci_high"):
                if row.get(field) is not None:
                    number(row[field], f"{location}.{field}")


def _comparison_scale(rows: list[dict[str, Any]]) -> None:
    budgets = sorted({float(row["budget"]) for row in rows})
    if not budgets:
        return
    padding = (budgets[-1] - budgets[0]) * 0.12 if len(budgets) > 1 else 1.0
    low, high = budgets[0] - padding, budgets[-1] + padding
    if not all(map(math.isfinite, (low, high, high - low))):
        index = next(i for i, row in enumerate(rows) if row["budget"] == budgets[-1])
        raise ValueError(f"report.json rows[{index}].budget overflows the comparison scale")

    gap = min((b - a for a, b in pairwise(budgets)), default=1.0)
    present = {row["selector"] for row in rows}
    selectors = [name for name in _COMPARISON_SELECTORS if name in present]
    offsets = {
        name: (i - (len(selectors) - 1) / 2) * gap * 0.06 for i, name in enumerate(selectors)
    }
    for index, row in enumerate(rows):
        if row["selector"] not in offsets or row["truth_kind"] not in ("development", "held_out"):
            continue
        shifted = row["budget"] + offsets[row["selector"]]
        if not math.isfinite(shifted) or not math.isfinite(shifted - low):
            raise ValueError(f"report.json rows[{index}].budget overflows the selector position")


def validate_report(report: dict[str, Any]) -> float:
    _text(report, "report.json", "config", "label")
    settings = mapping(report.get("settings"), "report.json settings")
    seeds = settings.get("seeds", [])
    if not isinstance(seeds, list):
        raise ValueError("report.json settings.seeds must be a list of integers")
    for index, seed in enumerate(seeds):
        _count(seed, f"report.json settings.seeds[{index}]")
    _probability(settings.get("threshold"), "report.json settings.threshold")
    _nonnegative(settings.get("noise_std"), "report.json settings.noise_std")
    runtime = mapping(report.get("runtime_seconds"), "report.json runtime_seconds")
    _text(runtime, "report.json runtime_seconds", "label")
    _nonnegative(runtime.get("value"), "report.json runtime_seconds.value")
    _rows(report.get("rows"), "rows")
    _comparison_scale(report["rows"])
    _rows(report.get("identification_cost", []), "identification_cost")
    return _nonnegative(settings.get("episode_budget"), "report.json settings.episode_budget")


def plottable(value: float) -> bool:
    return value > 0 and math.isfinite(value * 1.25)


def _series(value: object, path: str) -> list[float]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path} must be a nonempty list")
    for index, item in enumerate(value):
        if not plottable(number(item, f"{path}[{index}]")):
            raise ValueError(f"{path}[{index}] must be positive and fit the plot scale")
    return value


def _measurement(step: dict[str, Any], path: str, domain: str) -> float:
    experiment = mapping(step.get("experiment"), f"{path}.experiment")
    sample = mapping(step.get("observation"), f"{path}.observation")
    times = _series(experiment.get("times"), f"{path}.experiment.times")
    try:
        validate_times(times)
    except ValueError as error:
        raise ValueError(f"{path}.experiment.times: {error}") from error
    growth = domain == "growth"
    if not growth and "n0" in experiment:
        raise ValueError(f"{path}.experiment.n0 is invalid for predator_prey")
    for key in ("n0",) if growth else ("prey0", "predator0"):
        field = f"{path}.experiment.{key}"
        high = GROWTH_INITIAL_HIGH if growth else PREDATOR_PREY_INITIAL_HIGH
        validate_initial(field, number(experiment.get(key), field), INITIAL_LOW, high)
    for key in ("values",) if growth else ("prey", "predator"):
        series = _series(sample.get(key), f"{path}.observation.{key}")
        if len(series) != len(times):
            raise ValueError(f"{path}.observation.{key} must match experiment.times")
    cost = number(sample.get("cost"), f"{path}.observation.cost")
    if not math.isclose(cost, measurement_cost(len(times))):
        raise ValueError(f"{path}.observation.cost must match the measurement count")
    return cost


def _posterior(value: object, names: list[str], path: str) -> None:
    posterior = mapping(value, path)
    if posterior.keys() != set(names) or len(names) != len(posterior):
        raise ValueError(f"{path} must have one weight per candidate")
    total = sum(_probability(weight, f"{path}.{name}") for name, weight in posterior.items())
    if not math.isclose(total, 1):
        raise ValueError(f"{path} weights must sum to 1")


def validate_record(record: dict[str, Any], path: str, domain: str, budget: float) -> None:
    settings = mapping(record.get("settings"), f"{path}.settings")
    names = settings.get("library")
    if (
        not isinstance(names, list)
        or not names
        or not all(isinstance(n, str) and n.strip() for n in names)
    ):
        raise ValueError(f"{path}.settings.library must be a nonempty list of candidate names")
    _probability(settings.get("threshold"), f"{path}.settings.threshold")
    if "decision" not in record or record["decision"] not in [None, *names]:
        raise ValueError(f"{path}.decision must be a candidate name or null")
    steps = record.get("steps")
    if not isinstance(steps, list):
        raise ValueError(f"{path}.steps must be a list")
    spent = 0.0
    for index, item in enumerate(steps):
        location = f"{path}.steps[{index}]"
        step = mapping(item, location)
        spent += _measurement(step, location, domain)
        if not math.isclose(number(step.get("spent"), f"{location}.spent"), spent):
            raise ValueError(f"{location}.spent must equal cumulative observation cost")
        if spent > budget + _BUDGET_TOLERANCE:
            raise ValueError(f"{location}.spent exceeds report.json settings.episode_budget")
        _posterior(step.get("posterior"), names, f"{location}.posterior")
        if not isinstance(step.get("adequate", True), bool):
            raise ValueError(f"{location}.adequate must be a boolean")
