import json
from pathlib import Path
from typing import Any

import pytest

from axiom.dashboard.__main__ import main


def write_run(run: Path, field: str = "", value: object = None) -> None:
    entry: dict[str, Any] = {
        "file": "trial.json",
        "truth": "logistic",
        "truth_parameters": {"rate": 1, "capacity": 100},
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
            "settings": {"seeds": [0], "threshold": 0.95, "episode_budget": 3},
        },
        "trial": record,
    }
    if field:
        *parents, key = field.split(".")
        target: Any = documents
        for part in parents:
            target = target[int(part)] if isinstance(target, list) else target[part]
        target[int(key) if key.isdigit() else key] = value
    (run / "episodes").mkdir(exist_ok=True)
    (run / "report.json").write_text(json.dumps(documents["report"]), encoding="utf-8")
    (run / "episodes/trial.json").write_text(json.dumps(documents["trial"]), encoding="utf-8")


@pytest.mark.parametrize(
    ("field", "value"),
    [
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
    assert "python -m axiom.demo" in message
    assert out.read_bytes() == original
    write_run(tmp_path)
    assert main(args) == 0
    assert out.read_bytes() == original


@pytest.mark.parametrize("field", ["report.episodes", "trial.steps"])
def test_empty_replay_lists_are_valid(tmp_path: Path, field: str) -> None:
    write_run(tmp_path, field, [])
    assert main([str(tmp_path), "--out", str(tmp_path / "replay.html")]) == 0


def test_dashboard_does_not_mask_curve_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken_curve(*_args: object) -> None:
        raise TypeError("curve bug")

    write_run(tmp_path)
    monkeypatch.setattr("axiom.dashboard.data.truth_curve", broken_curve)
    with pytest.raises(TypeError, match="curve bug"):
        main([str(tmp_path), "--out", str(tmp_path / "replay.html")])
