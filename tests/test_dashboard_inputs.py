import json
import math
import sys
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from axiom.dashboard import load_run
from axiom.dashboard.__main__ import main

_MISSING = object()


def write_run(run: Path, field: str = "", value: object = None) -> None:
    entry: dict[str, Any] = {
        "file": "trial.json",
        "truth": "richards",
        "selector": "random",
        "seed": 0,
        "truth_kind": "held_out",
        "truth_parameters": {"rate": 1, "capacity": 100, "shape": 1},
        "domain": "growth",
    }
    record: dict[str, Any] = {
        "decision": None,
        "settings": {"library": ["logistic"], "threshold": 0.95},
        "steps": [
            {
                "experiment": {"times": [1, 2], "n0": 5},
                "observation": {"cost": 1.2, "values": [12, 28]},
                "posterior": {"logistic": 1},
                "spent": 1.2,
            }
        ],
    }
    documents: dict[str, Any] = {
        "report": {
            "episodes": [entry],
            "config": "smoke",
            "label": "simulation",
            "runtime_seconds": {"value": 1, "label": "measured"},
            "rows": [],
            "identification_cost": [],
            "settings": {"noise_std": 0.3, "seeds": [0], "threshold": 0.95, "episode_budget": 3},
        },
        "trial": record,
    }
    if field:
        *parents, key = field.split(".")
        target: Any = documents
        for part in parents:
            target = target[int(part)] if isinstance(target, list) else target[part]
        if value is _MISSING:
            del target[key]
        else:
            target[int(key) if key.isdigit() else key] = value
    (run / "episodes").mkdir(exist_ok=True)
    (run / "report.json").write_text(json.dumps(documents["report"]), encoding="utf-8")
    (run / "episodes/trial.json").write_text(json.dumps(documents["trial"]), encoding="utf-8")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("trial.steps.0.observation.values.0", 1.7e308),
        ("trial.steps.0.experiment.times", [5e-324, 1e-323]),
        *[
            ("trial.steps.0.experiment.times", [math.ulp(0.0), k * math.ulp(0.0)])
            for k in (31, 59, 91, 1710, 1711)
        ],
        ("report.rows", [{}]),
        ("report.runtime_seconds.label", _MISSING),
        ("report.config", None),
        ("report.label", None),
        ("report.identification_cost", [{}]),
        ("report.episodes.0.selector", _MISSING),
        ("report.episodes.0.seed", 10**30),
        ("report.episodes.0.truth_kind", _MISSING),
        ("report.settings", _MISSING),
        ("report.settings.episode_budget", _MISSING),
        ("report.settings.episode_budget", -1),
        ("report.settings.episode_budget", 1),
        ("report.settings.threshold", _MISSING),
        ("report.settings.threshold", 1.1),
        ("report.settings.noise_std", -1),
        ("report.runtime_seconds", _MISSING),
        ("report.runtime_seconds.value", -1),
        ("report.rows", _MISSING),
        ("report.rows", [None]),
        ("report.identification_cost", {}),
        ("report.episodes.0.truth_parameters.shape", 2000),
        ("report.episodes.0.truth_parameters.shape", 1e-320),
        ("report.episodes.0.truth_parameters.capacity", 1e-320),
        ("report.episodes.0.truth_parameters.rate", 10**30),
        ("trial.settings.threshold", -0.1),
        ("trial.steps.0.observation.values.0", 10**30),
        ("trial.steps.0.observation.cost", -1),
        ("trial.steps.0.observation.cost", 1.3),
        ("trial.steps.0.spent", -1),
        ("trial.steps.0.spent", 1.3),
        ("trial.steps.0.posterior.logistic", -0.1),
        ("trial.steps.0.posterior.logistic", 1.1),
        ("trial.steps.0.posterior", {"logistic": 0.5}),
        ("trial.steps.0.posterior", {"logistic": 1, "other": 0}),
        ("trial.steps.0.experiment.times", [2, 1]),
        ("trial.steps.0.experiment.times", [2, 2]),
        ("trial.steps.0.experiment.times", [1, 21]),
        ("trial.steps.0.experiment.n0", 1001),
        ("report.settings", None),
        ("report.settings.seeds", "0"),
        ("report.settings.threshold", False),
        ("report.settings.episode_budget", []),
        ("report.episodes.0.file", None),
        ("report.episodes.0.file", "NUL.json"),
        ("report.episodes.0.file", ""),
        ("report.episodes.0.file", "../trial.json"),
        ("report.episodes.0.file", r"C:\trial.json"),
        ("report.episodes.0.truth", []),
        ("report.episodes.0.domain", []),
        ("report.episodes.0.truth_parameters", None),
        ("report.episodes.0.truth_parameters", {"rate": 1}),
        ("report.episodes.0.truth_parameters", {"rate": 1, "capacity": 100, "extra": 2}),
        ("report.episodes.0.truth_parameters.rate", True),
        ("trial", None),
        ("trial.settings", None),
        ("trial.settings.library", "logistic"),
        ("trial.settings.library", [None]),
        ("trial.settings.threshold", None),
        ("trial.steps", None),
        ("trial.steps", {}),
        ("trial.steps.0", None),
        ("trial.steps.0.experiment", []),
        ("trial.steps.0.experiment.times", []),
        ("trial.steps.0.experiment.n0", None),
        ("trial.steps.0.observation", None),
        ("trial.steps.0.observation.values", [1]),
        ("trial.steps.0.observation.cost", "1"),
        ("trial.steps.0.posterior", None),
        ("trial.steps.0.spent", False),
        ("trial.decision", []),
        ("trial.steps.0.adequate", None),
    ],
)
def test_invalid_replay_preserves_output_until_corrected(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], field: str, value: object
) -> None:
    out = tmp_path / "replay.html"
    args = [str(tmp_path), "--out", str(out)]
    write_run(tmp_path)
    assert main(args) == 0
    original = out.read_bytes()
    write_run(tmp_path, field, value)
    with pytest.raises(SystemExit) as failure:
        main(args)
    assert failure.value.code == 2
    message = capsys.readouterr().err
    assert f"{field.split('.')[0]}.json" in message
    assert field.removesuffix(".0").split(".")[-1] in message
    if field == "trial.steps.0.experiment.times":
        assert "trial.json.steps[0].experiment.times" in message
    assert "python -m axiom.demo" in message
    assert out.read_bytes() == original
    write_run(tmp_path)
    assert main(args) == 0
    assert out.read_bytes() == original


@pytest.mark.parametrize("field", ["report.episodes", "trial.steps"])
def test_empty_replay_lists_are_valid(tmp_path: Path, field: str) -> None:
    write_run(tmp_path, field, [])
    assert main([str(tmp_path), "--out", str(tmp_path / "replay.html")]) == 0


def test_large_shape_with_representable_initial_fraction(tmp_path: Path) -> None:
    write_run(
        tmp_path, "report.episodes.0.truth_parameters", {"rate": 1, "capacity": 5, "shape": 2000}
    )
    assert main([str(tmp_path), "--out", str(tmp_path / "replay.html")]) == 0


@pytest.mark.parametrize("error", [TypeError, ZeroDivisionError])
def test_dashboard_does_not_mask_curve_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    def broken_curve(*_args: object) -> None:
        raise error("curve bug")

    write_run(tmp_path)
    monkeypatch.setattr("axiom.dashboard.data.truth_curve", broken_curve)
    with pytest.raises(error, match="curve bug"):
        main([str(tmp_path), "--out", str(tmp_path / "replay.html")])


@pytest.mark.parametrize(
    "end",
    [
        *(k * math.ulp(0.0) for k in (60, 61, 1712)),
        *(
            math.nextafter(edge, direction)
            for edge in (sys.float_info.min, 60 * sys.float_info.min)
            for direction in (0.0, edge, math.inf)
        ),
        5e-21,
        5e-12,
        20.0,
    ],
)
def test_truth_and_fit_preserve_resolvable_times(tmp_path: Path, end: float) -> None:
    write_run(tmp_path, "trial.steps.0.experiment.times", [math.ulp(0.0), end])
    step = load_run(tmp_path)["episodes"][0]["steps"][0]
    times = step["truth"]["times"]
    assert len(times) == 60
    assert times[0] > 0
    assert times[-1] == end
    assert all(a < b for a, b in pairwise(times))
    assert times == np.linspace(end / 60, end, 60).tolist()
    assert step["fits"]["logistic"]["curve"]["times"] == times


_SELECTORS = (
    "random",
    "space_filling",
    "query_by_committee",
    "expected_information_gain",
    "residual",
    "robust",
)


def comparison_rows(budgets: list[float], count: int = 1) -> list[dict[str, Any]]:
    return [
        dict(
            domain="growth" if budget == budgets[0] else "predator_prey",
            selector=selector,
            truth_kind="held_out" if selector == "robust" else "development",
            budget=budget,
            episodes=1,
            correct=1,
            rate=1,
            ci_low=0,
            ci_high=1,
        )
        for selector in _SELECTORS[:count]
        for budget in budgets
    ]


@pytest.mark.parametrize(
    "rows",
    [
        comparison_rows([0, 1.79e308]),
        comparison_rows([1.5e308, 0]),
        comparison_rows([0, 1.44e308], 4),
        comparison_rows([1.685e308, 1.785e308], 6)[::-1],
    ],
)
def test_invalid_comparison_preserves_replay(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rows: list[dict[str, Any]]
) -> None:
    out = tmp_path / "replay.html"
    args = [str(tmp_path), "--out", str(out)]
    valid = comparison_rows([1.44e308, 0])
    write_run(tmp_path, "report.rows", valid)
    assert main(args) == 0
    original = out.read_bytes()
    write_run(tmp_path, "report.rows", rows)
    with pytest.raises(SystemExit) as failure:
        main(args)
    assert failure.value.code == 2
    message = capsys.readouterr().err
    assert "report.json rows[" in message
    assert "].budget" in message
    assert "python -m axiom.demo" in message
    assert out.read_bytes() == original
    write_run(tmp_path, "report.rows", valid)
    assert main(args) == 0
    assert out.read_bytes() == original


@pytest.mark.parametrize(
    "rows",
    [
        comparison_rows([sys.float_info.max], 6),
        comparison_rows([math.nextafter(sys.float_info.max, 0), sys.float_info.max], 6),
        comparison_rows([0, math.ulp(0.0)], 6),
        comparison_rows([1.685e308, 1.785e308], 5),
        comparison_rows([1.685e308, 1.785e308], 6)[:-1],
        comparison_rows([1.44e308, 0, 3, 0], 6),
        comparison_rows([0, 1.44e308], 3) + [comparison_rows([0])[0] | {"selector": "custom"}],
        [
            row | {"truth_kind": "other"}
            if row["selector"] in (_SELECTORS[0], _SELECTORS[3])
            else row
            for row in comparison_rows([0, 1.44e308], 4)
        ],
    ],
)
def test_supported_comparison_preserves_rows(tmp_path: Path, rows: list[dict[str, Any]]) -> None:
    write_run(tmp_path, "report.rows", rows)
    assert load_run(tmp_path)["rows"] == rows
