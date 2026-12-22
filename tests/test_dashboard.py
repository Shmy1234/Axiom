import json
import math
import re
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from axiom.dashboard import build_dashboard, load_run, render
from axiom.dashboard.__main__ import main as dashboard_main
from axiom.dashboard.data import truth_curve
from axiom.dashboard.page import template
from axiom.demo import main as demo_main
from axiom.demo import run_demo
from axiom.envs import (
    GrowthExperiment,
    HollingII,
    HollingIII,
    Logistic,
    LotkaVolterra,
    Observation,
    PredatorPreyLaw,
    growth_trajectory,
)
from axiom.eval.benchmark import BenchmarkConfig, run_benchmark
from axiom.eval.domains import GROWTH
from axiom.hypotheses import fit, growth_library

TIMES = (2.0, 4.0)
CONFIG = BenchmarkConfig("tiny", (GROWTH,), (0,), (1.5, 3.0), 0.3, TIMES, 4, 8, 0.95)


def embedded(page: str) -> dict[str, Any]:
    match = re.search(r'<script id="axiom-data" type="application/json">(.*?)</script>', page, re.S)
    assert match
    loaded: dict[str, Any] = json.loads(match.group(1).replace("<\\/", "</"))
    return loaded


def test_load_run_attaches_a_ground_truth_curve_to_every_step(tmp_path: Path) -> None:
    run_benchmark(CONFIG, tmp_path)
    run = load_run(tmp_path)
    assert len(run["episodes"]) == 12
    for episode in run["episodes"]:
        assert episode["truth_parameters"]
        for step in episode["steps"]:
            curve = step["truth"]
            assert len(curve["times"]) == len(curve["values"]) > 0
            assert all(value > 0 for value in curve["values"])


def test_dashboard_fits_each_candidate_using_only_observations_through_the_step(
    tmp_path: Path,
) -> None:
    run_benchmark(CONFIG, tmp_path)
    episode = load_run(tmp_path)["episodes"][0]
    data = []
    for step in episode["steps"]:
        experiment = step["experiment"]
        sample = step["observation"]
        data.append(
            (
                GrowthExperiment(experiment["n0"], tuple(experiment["times"])),
                Observation(tuple(sample["values"]), sample["cost"]),
            )
        )
        expected = fit(growth_library(), data, CONFIG.noise_std)
        assert step["posterior"] == pytest.approx(expected.posterior)
        trace = step["fits"]["logistic"]
        params = trace["parameters"]
        assert params == pytest.approx(asdict(expected.laws["logistic"]))
        assert trace["curve"]["values"][-1] == pytest.approx(
            growth_trajectory(
                Logistic(**params), experiment["n0"], np.array([experiment["times"][-1]])
            )[0]
        )


def test_the_page_embeds_the_run_data_and_stays_valid_script_content(tmp_path: Path) -> None:
    run_benchmark(CONFIG, tmp_path)
    payload = load_run(tmp_path)
    payload["episodes"][0]["note"] = "</script><b>x</b>"
    page = render(payload, template())
    assert "__AXIOM_DATA__" not in page
    assert page.count("</script>") == 2
    assert embedded(page)["episodes"][0]["note"] == "</script><b>x</b>"


def test_build_dashboard_writes_a_self_contained_page(tmp_path: Path) -> None:
    run_benchmark(CONFIG, tmp_path / "run")
    target = build_dashboard(tmp_path / "run", tmp_path / "site" / "index.html")
    page = target.read_text(encoding="utf-8")
    assert embedded(page)["label"] == "synthetic simulation"
    assert "src=" not in page
    assert 'href="http' not in page


def test_the_demo_command_builds_the_dashboard_and_opens_it(tmp_path: Path) -> None:
    opened: list[str] = []
    page = run_demo("smoke", tmp_path, opened.append)
    assert page == tmp_path / "dashboard.html"
    assert page.exists()
    assert opened == [page.resolve().as_uri()]


def test_dashboard_command_explains_a_missing_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as failure:
        dashboard_main([str(tmp_path / "missing"), "--out", str(tmp_path / "dashboard.html")])
    assert failure.value.code == 2
    message = capsys.readouterr().err
    assert "report.json" in message
    assert "python -m axiom.demo" in message


@pytest.mark.parametrize(
    "law",
    [
        LotkaVolterra(1.0, 0.05, 0.02, 0.8),
        HollingII(1.0, 0.05, 0.02, 0.5, 0.4),
        HollingIII(1.0, 0.002, 0.001, 0.5, 0.4),
    ],
)
def test_truth_curve_computes_positive_predator_prey_series(law: PredatorPreyLaw) -> None:
    curve = truth_curve(law, {"prey0": 30.0, "predator0": 10.0, "times": [2.0, 6.0]})
    assert set(curve) == {"times", "prey", "predator"}
    assert len(curve["times"]) == len(curve["prey"]) == len(curve["predator"]) == 60
    assert all(v > 0 for v in curve["prey"] + curve["predator"])


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_render_rejects_non_finite_payload_values(bad: float) -> None:
    with pytest.raises(ValueError, match="Out of range float"):
        render({"value": bad}, template())


def test_dashboard_command_writes_html_and_rejects_malformed_or_incomplete_runs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run_dir = tmp_path / "run"
    run_benchmark(CONFIG, run_dir)
    out_file = tmp_path / "site" / "dashboard.html"
    assert dashboard_main([str(run_dir), "--out", str(out_file)]) == 0
    assert out_file.exists()
    assert "dashboard.html" in capsys.readouterr().out

    malformed = tmp_path / "malformed"
    malformed.mkdir()
    (malformed / "report.json").write_text("{", encoding="utf-8")
    with pytest.raises(SystemExit) as bad_json:
        dashboard_main([str(malformed), "--out", str(tmp_path / "bad.html")])
    assert bad_json.value.code == 2
    assert "python -m axiom.demo" in capsys.readouterr().err

    missing_ep = tmp_path / "missing_ep"
    missing_ep.mkdir()
    (missing_ep / "report.json").write_text(
        json.dumps({"episodes": [{"file": "absent.json", "truth": "logistic"}]}),
        encoding="utf-8",
    )
    with pytest.raises(SystemExit) as missing_file:
        dashboard_main([str(missing_ep), "--out", str(tmp_path / "missing.html")])
    assert missing_file.value.code == 2
    assert "cannot build dashboard" in capsys.readouterr().err

    with pytest.raises(SystemExit) as missing_out:
        dashboard_main([str(run_dir)])
    assert missing_out.value.code == 2
    assert "--out" in capsys.readouterr().err


def test_demo_cli_generates_smoke_dashboard_and_handles_invalid_arguments(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out_dir = tmp_path / "demo_out"
    assert demo_main(["--config", "smoke", "--out", str(out_dir), "--no-open"]) == 0
    assert (out_dir / "report.json").exists()
    assert (out_dir / "dashboard.html").exists()
    stdout = capsys.readouterr().out
    assert "Running smoke synthetic simulation" in stdout
    assert "dashboard.html" in stdout

    with pytest.raises(SystemExit) as bad_config:
        demo_main(["--config", "not_a_config", "--no-open"])
    assert bad_config.value.code == 2
    assert "invalid choice" in capsys.readouterr().err

    blocker = tmp_path / "not_a_directory"
    blocker.write_text("file", encoding="utf-8")
    with pytest.raises(SystemExit) as bad_out:
        demo_main(["--config", "smoke", "--out", str(blocker), "--no-open"])
    assert bad_out.value.code == 2
    assert "cannot generate demo" in capsys.readouterr().err


@pytest.mark.parametrize(
    "report",
    ["null", "[]", '{"episodes":null}', '{"episodes":{}}', '{"episodes":[null]}'],
)
def test_dashboard_rejects_malformed_episode_indexes_without_replacing_replay(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], report: str
) -> None:
    (tmp_path / "report.json").write_text(report, encoding="utf-8")
    replay = tmp_path / "dashboard.html"
    replay.write_bytes(b"previous replay")

    with pytest.raises(SystemExit) as failure:
        dashboard_main([str(tmp_path), "--out", str(replay)])

    assert failure.value.code == 2
    message = capsys.readouterr().err
    assert "report.json" in message
    assert "python -m axiom.demo" in message
    assert replay.read_bytes() == b"previous replay"
