import json
from dataclasses import astuple
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from axiom.envs import GrowthExperiment, Observation, Richards
from axiom.eval import EpisodeSettings, Step
from axiom.eval.__main__ import main as eval_main
from axiom.eval.benchmark import (
    DEMO,
    DEMO_PREDATOR_PREY,
    FULL,
    SMOKE,
    BenchmarkConfig,
    run_benchmark,
)
from axiom.eval.domains import GROWTH, PREDATOR_PREY, episode_streams, truth_law
from axiom.eval.model import Episode
from axiom.eval.report import (
    Outcome,
    decision_at_budget,
    identification_cost,
    summarize,
    summarize_identification,
)
from axiom.hypotheses import growth_library

TIMES = (2.0, 4.0)


def episode(posteriors: list[dict[str, float]], decision: str | None) -> Episode:
    steps = tuple(
        Step(GrowthExperiment(10.0, TIMES), Observation((1.0, 1.0), 1.5), 1.5 * (i + 1), p)
        for i, p in enumerate(posteriors)
    )
    settings = EpisodeSettings(growth_library(), 0.3, TIMES, 4)
    return Episode(steps, decision, settings, 0)


def test_smoke_and_full_configurations_follow_the_evaluation_protocol() -> None:
    assert SMOKE.domains == (GROWTH,)
    assert SMOKE.seeds == (0, 1)
    assert SMOKE.budgets == (3.0, 4.5)
    assert FULL.domains == (GROWTH, PREDATOR_PREY)
    assert FULL.seeds == tuple(range(10))
    assert FULL.budgets == (3.0, 6.0, 9.0, 15.0)
    assert FULL.noise_std == 0.3
    assert FULL.pool_size == 32
    assert FULL.times == (2.0, 4.0, 6.0, 8.0, 10.0)
    assert FULL.information_gain_samples == 64
    assert [len(d.development) for d in FULL.domains] == [2, 2]
    assert [len(d.held_out) for d in FULL.domains] == [1, 1]


@given(seed=st.integers(0, 50), law_index=st.integers(0, 2))
def test_truth_is_a_function_of_the_episode_not_of_the_selector_and_stays_in_range(
    seed: int, law_index: int
) -> None:
    spec = (*GROWTH.development, *GROWTH.held_out)[law_index]
    first = truth_law(spec, episode_streams(0, law_index, seed).truth)
    again = truth_law(spec, episode_streams(0, law_index, seed).truth)
    assert first == again
    for value, (low, high) in zip(astuple(first), spec.ranges, strict=True):
        assert low <= value <= high


def test_streams_are_independent_per_seed_and_per_law() -> None:
    a = episode_streams(0, 0, 3)
    assert a == episode_streams(0, 0, 3)
    others = {episode_streams(0, 0, 4), episode_streams(0, 1, 3), episode_streams(1, 0, 3)}
    assert a not in others
    assert len({a.noise, a.pool, a.selector}) == 3


def test_decisions_are_read_from_trace_prefixes() -> None:
    posteriors = [{"logistic": 0.6, "gompertz": 0.4}, {"logistic": 0.97, "gompertz": 0.03}]
    ep = episode(posteriors, "logistic")
    assert decision_at_budget(ep, 1.4, 0.95) is None
    assert decision_at_budget(ep, 1.5, 0.95) is None
    assert decision_at_budget(ep, 3.0, 0.95) == "logistic"
    assert decision_at_budget(ep, 3.0, 0.99) is None


def test_identification_cost_is_where_the_true_law_stays_above_the_threshold() -> None:
    dips = [{"a": 0.96}, {"a": 0.5}, {"a": 0.97}, {"a": 0.99}]
    assert identification_cost(episode(dips, "a"), "a", 0.95) == 4.5
    never = [{"a": 0.5}, {"a": 0.6}]
    assert identification_cost(episode(never, None), "a", 0.95) is None
    assert identification_cost(episode([], None), "a", 0.95) is None


def test_summary_counts_correct_abstained_and_wrong_by_truth_kind() -> None:
    def outcome(kind: str, truth: str, decision: str | None) -> Outcome:
        return Outcome("growth", "random", kind, truth, 3.0, decision)

    outcomes = [
        outcome("development", "logistic", "logistic"),
        outcome("development", "logistic", None),
        outcome("development", "gompertz", "logistic"),
        outcome("development", "gompertz", "gompertz"),
        outcome("held_out", "richards", None),
        outcome("held_out", "richards", "logistic"),
    ]
    rows = {r["truth_kind"]: r for r in summarize(outcomes)}
    dev, held = rows["development"], rows["held_out"]
    assert (dev["episodes"], dev["correct"], dev["abstained"], dev["wrong"]) == (4, 2, 1, 1)
    assert dev["rate"] == 0.5
    assert (held["episodes"], held["correct"], held["abstained"], held["wrong"]) == (2, 1, 0, 1)
    assert held["rate"] == 0.5
    for row in rows.values():
        assert row["correct"] + row["abstained"] + row["wrong"] == row["episodes"]
    assert 0.0 <= held["ci_low"] <= 0.5 <= held["ci_high"] <= 1.0


def test_a_minimal_benchmark_writes_a_labelled_report_and_one_record_per_episode(
    tmp_path: Path,
) -> None:
    config = BenchmarkConfig(
        name="tiny",
        domains=(GROWTH,),
        seeds=(0,),
        budgets=(1.5, 3.0),
        noise_std=0.3,
        times=TIMES,
        pool_size=4,
        information_gain_samples=8,
        threshold=0.95,
    )
    ticks = iter(range(100))
    run_benchmark(config, tmp_path, clock=lambda: float(next(ticks)))
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["label"] == "synthetic simulation"
    assert report["config"] == "tiny"
    assert report["runtime_seconds"] == {"value": 1.0, "label": "measured"}
    assert len(report["rows"]) == 4 * 2 * 2
    assert len(list((tmp_path / "episodes").glob("*.json"))) == 4 * 3
    assert {
        "domain",
        "selector",
        "truth_kind",
        "budget",
        "episodes",
        "correct",
        "abstained",
        "wrong",
        "rate",
        "ci_low",
        "ci_high",
    } <= set(report["rows"][0])
    assert "identification_cost" in report


def test_the_report_indexes_every_episode_with_its_hidden_truth(tmp_path: Path) -> None:
    config = BenchmarkConfig("tiny", (GROWTH,), (0,), (1.5, 3.0), 0.3, TIMES, 4, 8, 0.95)
    run_benchmark(config, tmp_path)
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    index = report["episodes"]
    assert len(index) == 4 * 3
    files = {p.name for p in (tmp_path / "episodes").glob("*.json")}
    assert {entry["file"] for entry in index} == files
    entry = next(e for e in index if e["truth"] == "richards" and e["selector"] == "random")
    assert entry["domain"] == "growth"
    assert entry["truth_kind"] == "held_out"
    assert entry["seed"] == 0
    truth = truth_law(GROWTH.held_out[0], episode_streams(0, 2, 0).truth)
    assert isinstance(truth, Richards)
    assert entry["truth_parameters"] == {
        "rate": truth.rate,
        "capacity": truth.capacity,
        "shape": truth.shape,
    }


def test_demo_configurations_cover_one_domain_each_with_the_protocol_settings() -> None:
    assert DEMO.domains == (GROWTH,)
    assert DEMO_PREDATOR_PREY.domains == (PREDATOR_PREY,)
    for config in (DEMO, DEMO_PREDATOR_PREY):
        assert config.noise_std == FULL.noise_std
        assert config.times == FULL.times
        assert config.threshold == FULL.threshold
        assert config.episode_budget == 9.0


def test_identification_cost_is_none_if_final_step_drops_below_threshold() -> None:
    dropped = [{"a": 0.98}, {"a": 0.99}, {"a": 0.40}]
    assert identification_cost(episode(dropped, None), "a", 0.95) is None


def test_summarize_identification_handles_zero_one_and_multiple_episodes() -> None:
    assert summarize_identification({}) == []
    rows = summarize_identification(
        {("growth", "random"): [3.0], ("growth", "space_filling"): [3.0, 6.0]}
    )
    assert rows[0] == {
        "domain": "growth",
        "selector": "random",
        "identified": 1,
        "mean": None,
        "ci_low": None,
        "ci_high": None,
    }
    assert rows[1]["identified"] == 2
    assert rows[1]["mean"] == 4.5
    assert rows[1]["ci_low"] < 4.5 < rows[1]["ci_high"]


def test_eval_cli_rejects_invalid_config_and_missing_output(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as bad_config:
        eval_main(["unknown", "--out", "ignored"])
    assert bad_config.value.code == 2
    assert "invalid choice" in capsys.readouterr().err
    with pytest.raises(SystemExit) as missing_out:
        eval_main(["smoke"])
    assert missing_out.value.code == 2
    assert "--out" in capsys.readouterr().err


def test_eval_cli_runs_smoke_and_writes_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = eval_main(["smoke", "--out", str(tmp_path)])
    assert code == 0
    assert (tmp_path / "report.json").exists()
    assert "report.json" in capsys.readouterr().out
