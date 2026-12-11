import json
import re
from pathlib import Path
from typing import Any

import pytest

from axiom.dashboard import build_dashboard, load_run, render
from axiom.dashboard.__main__ import main as dashboard_main
from axiom.dashboard.page import template
from axiom.demo import run_demo
from axiom.eval.benchmark import BenchmarkConfig, run_benchmark
from axiom.eval.domains import GROWTH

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
