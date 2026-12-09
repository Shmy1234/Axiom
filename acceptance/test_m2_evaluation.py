import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    HollingII,
    Logistic,
    LotkaVolterra,
    PopulationGrowth,
    PredatorPrey,
)
from axiom.eval import EpisodeSettings, mean_interval, run_episode, wilson_interval
from axiom.hypotheses import growth_library, predator_prey_library
from axiom.select import (
    ExpectedInformationGain,
    QueryByCommittee,
    RandomSelector,
    Selector,
    SpaceFillingSelector,
)

pytestmark = pytest.mark.xfail(strict=True, reason="pending: Milestone 2")

TIMES = (2.0, 4.0, 6.0, 8.0, 10.0)
SELECTOR_NAMES = {"random", "space_filling", "query_by_committee", "expected_information_gain"}


def test_wilson_interval_matches_reference() -> None:
    assert wilson_interval(8, 10) == pytest.approx(
        (0.4901624715366418, 0.9433178485456248), abs=1e-9
    )
    assert wilson_interval(0, 10) == pytest.approx((0.0, 0.2775327998628892), abs=1e-9)
    assert wilson_interval(20, 20) == pytest.approx((0.8388748419471806, 1.0), abs=1e-9)


def test_mean_interval_matches_reference() -> None:
    assert mean_interval([1.0, 2.0, 3.0, 4.0, 5.0]) == pytest.approx(
        (3.0, 1.0367568385224428, 4.963243161477557), abs=1e-9
    )
    assert mean_interval([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]) == pytest.approx(
        (5.0, 3.21251208176379, 6.787487918236209), abs=1e-9
    )


def growth_episode_json(episode_seed: int) -> str:
    env = PopulationGrowth(
        law=Logistic(rate=1.0, capacity=100.0), noise_std=0.3, budget=10.0, seed=1
    )
    settings = EpisodeSettings(library=growth_library(), noise_std=0.3, times=TIMES, pool_size=16)
    return run_episode(env, RandomSelector(seed=2), settings, seed=episode_seed).to_json()


def test_episode_spends_budget_in_whole_experiments() -> None:
    env = PopulationGrowth(
        law=Logistic(rate=1.0, capacity=100.0), noise_std=0.3, budget=10.0, seed=1
    )
    settings = EpisodeSettings(library=growth_library(), noise_std=0.3, times=TIMES, pool_size=16)
    episode = run_episode(env, RandomSelector(seed=2), settings, seed=3)
    assert len(episode.steps) == 6
    assert env.remaining_budget == pytest.approx(1.0)
    for i, step in enumerate(episode.steps, start=1):
        assert step.spent == pytest.approx(1.5 * i)
        assert isinstance(step.experiment, GrowthExperiment)
        assert step.experiment.times == TIMES
        assert 1.0 <= step.experiment.n0 <= 1000.0
        assert set(step.posterior) == {"logistic", "gompertz"}
        assert sum(step.posterior.values()) == pytest.approx(1.0, abs=1e-9)
    final = episode.steps[-1].posterior
    top = max(final, key=lambda name: final[name])
    assert episode.decision == (top if final[top] >= 0.95 else None)


def test_run_record_is_reproducible_json() -> None:
    first = growth_episode_json(3)
    assert first == growth_episode_json(3)
    assert first != growth_episode_json(4)
    record = json.loads(first)
    assert {"schema", "label", "settings", "steps", "decision"} <= set(record)
    assert record["label"] == "synthetic simulation"
    assert len(record["steps"]) == 6


SELECTORS: dict[str, Callable[[], Selector]] = {
    "random": lambda: RandomSelector(seed=7),
    "space_filling": SpaceFillingSelector,
    "query_by_committee": QueryByCommittee,
    "expected_information_gain": lambda: ExpectedInformationGain(
        noise_std=0.05, samples=64, seed=7
    ),
}


@pytest.mark.parametrize("selector_name", sorted(SELECTORS))
@pytest.mark.parametrize(
    ("truth", "name"),
    [
        (Logistic(rate=1.0, capacity=100.0), "logistic"),
        (Gompertz(rate=0.6, capacity=200.0), "gompertz"),
    ],
)
def test_easy_growth_episode_names_true_law(
    selector_name: str, truth: Logistic | Gompertz, name: str
) -> None:
    env = PopulationGrowth(law=truth, noise_std=0.05, budget=15.0, seed=11)
    settings = EpisodeSettings(library=growth_library(), noise_std=0.05, times=TIMES, pool_size=16)
    episode = run_episode(env, SELECTORS[selector_name](), settings, seed=5)
    assert episode.decision == name


@pytest.mark.parametrize(
    ("truth", "name"),
    [
        (
            LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8),
            "lotka_volterra",
        ),
        (
            HollingII(
                prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4
            ),
            "holling_ii",
        ),
    ],
)
def test_easy_predator_prey_episode_names_true_law(
    truth: LotkaVolterra | HollingII, name: str
) -> None:
    env = PredatorPrey(law=truth, noise_std=0.05, budget=4.5, seed=11)
    settings = EpisodeSettings(
        library=predator_prey_library(), noise_std=0.05, times=TIMES, pool_size=8
    )
    selector = ExpectedInformationGain(noise_std=0.05, samples=32, seed=7)
    episode = run_episode(env, selector, settings, seed=5)
    assert len(episode.steps) == 3
    assert episode.decision == name


def test_smoke_benchmark_writes_labelled_report(tmp_path: Path) -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "axiom.eval", "smoke", "--out", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["label"] == "synthetic simulation"
    rows = report["rows"]
    assert {row["selector"] for row in rows} == SELECTOR_NAMES
    assert {row["domain"] for row in rows} == {"growth"}
    assert {row["truth_kind"] for row in rows} == {"development", "held_out"}
    assert {row["budget"] for row in rows} == {3.0, 4.5}
    assert len(rows) == 4 * 2 * 2
    for row in rows:
        expected_episodes = 4 if row["truth_kind"] == "development" else 2
        assert row["episodes"] == expected_episodes
        if row["truth_kind"] == "development":
            assert row["correct"] + row["wrong"] + row["abstained"] == row["episodes"]
        else:
            assert row["correct"] == row["abstained"]
            assert row["abstained"] + row["wrong"] == row["episodes"]
        assert row["rate"] == pytest.approx(row["correct"] / row["episodes"])
        assert 0.0 <= row["ci_low"] <= row["rate"] <= row["ci_high"] <= 1.0
    assert len(list((tmp_path / "episodes").glob("*.json"))) == 4 * 6
