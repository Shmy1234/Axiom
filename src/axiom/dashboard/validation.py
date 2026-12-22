import sys
from pathlib import PureWindowsPath
from typing import Any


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
    return value


def validate_report_settings(value: object) -> None:
    settings = mapping(value, "report.json settings")
    seeds = settings.get("seeds", [])
    if not isinstance(seeds, list) or not all(type(seed) is int for seed in seeds):
        raise ValueError("report.json settings.seeds must be a list of integers")
    for key in ("threshold", "episode_budget"):
        if key in settings:
            number(settings[key], f"report.json settings.{key}")


def _series(value: object, path: str) -> list[float]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path} must be a nonempty list")
    for index, item in enumerate(value):
        if number(item, f"{path}[{index}]") <= 0:
            raise ValueError(f"{path}[{index}] must be positive")
    return value


def _measurement(step: dict[str, Any], path: str, domain: str) -> None:
    experiment = mapping(step.get("experiment"), f"{path}.experiment")
    sample = mapping(step.get("observation"), f"{path}.observation")
    times = _series(experiment.get("times"), f"{path}.experiment.times")
    growth = domain == "growth"
    if not growth and "n0" in experiment:
        raise ValueError(f"{path}.experiment.n0 is invalid for predator_prey")
    for key in ("n0",) if growth else ("prey0", "predator0"):
        if number(experiment.get(key), f"{path}.experiment.{key}") <= 0:
            raise ValueError(f"{path}.experiment.{key} must be positive")
    for key in ("values",) if growth else ("prey", "predator"):
        series = _series(sample.get(key), f"{path}.observation.{key}")
        if len(series) != len(times):
            raise ValueError(f"{path}.observation.{key} must match experiment.times")
    number(sample.get("cost"), f"{path}.observation.cost")


def validate_record(record: dict[str, Any], path: str, domain: str) -> None:
    settings = mapping(record.get("settings"), f"{path}.settings")
    names = settings.get("library")
    if (
        not isinstance(names, list)
        or not names
        or not all(isinstance(n, str) and n.strip() for n in names)
    ):
        raise ValueError(f"{path}.settings.library must be a nonempty list of candidate names")
    if not 0 <= number(settings.get("threshold"), f"{path}.settings.threshold") <= 1:
        raise ValueError(f"{path}.settings.threshold must be between 0 and 1")
    if "decision" not in record or record["decision"] not in [None, *names]:
        raise ValueError(f"{path}.decision must be a candidate name or null")
    steps = record.get("steps")
    if not isinstance(steps, list):
        raise ValueError(f"{path}.steps must be a list")
    for index, item in enumerate(steps):
        location = f"{path}.steps[{index}]"
        step = mapping(item, location)
        _measurement(step, location, domain)
        number(step.get("spent"), f"{location}.spent")
        posterior = mapping(step.get("posterior"), f"{location}.posterior")
        for name in names:
            number(posterior.get(name), f"{location}.posterior.{name}")
        if not isinstance(step.get("adequate", True), bool):
            raise ValueError(f"{location}.adequate must be a boolean")
