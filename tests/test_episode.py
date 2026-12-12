import json
import math
from collections.abc import Sequence

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scipy.stats import binomtest
from scipy.stats import t as student_t

from axiom.envs import (
    GrowthExperiment,
    Logistic,
    LotkaVolterra,
    Observation,
    PopulationGrowth,
    PredatorPrey,
    PredatorPreyExperiment,
)
from axiom.eval import EpisodeSettings, mean_interval, run_episode, wilson_interval
from axiom.eval.episode import _run
from axiom.hypotheses import Belief, DomainExperiment, growth_library, predator_prey_library
from axiom.select import RandomSelector

TIMES = (2.0, 4.0, 6.0, 8.0, 10.0)


def growth_env(budget: float, seed: int = 1) -> PopulationGrowth:
    return PopulationGrowth(Logistic(1.0, 100.0), noise_std=0.3, budget=budget, seed=seed)


def growth_settings(pool: int = 8) -> EpisodeSettings:
    return EpisodeSettings(growth_library(), noise_std=0.3, times=TIMES, pool_size=pool)


class Recorder:
    def __init__(self) -> None:
        self.pools: list[Sequence[DomainExperiment]] = []
        self.histories: list[int] = []

    def choose(
        self,
        candidates: Sequence[DomainExperiment],
        belief: Belief,
        history: Sequence[DomainExperiment],
    ) -> int:
        self.pools.append(list(candidates))
        self.histories.append(len(history))
        return len(candidates) - 1


def test_the_trace_prefix_equals_the_run_with_the_smaller_budget() -> None:
    long = run_episode(growth_env(15.0), RandomSelector(2), growth_settings(), seed=3)
    short = run_episode(growth_env(6.0), RandomSelector(2), growth_settings(), seed=3)
    assert len(short.steps) == 4
    assert short.steps == long.steps[:4]


@given(budget=st.floats(0.0, 9.0))
@settings(deadline=None)
def test_budget_is_spent_in_whole_experiments_and_never_goes_negative(budget: float) -> None:
    env = growth_env(budget)
    episode = run_episode(env, RandomSelector(0), growth_settings(4), seed=0)
    assert len(episode.steps) == math.floor(budget / 1.5 + 1e-9)
    assert env.remaining_budget >= 0.0
    for step in episode.steps:
        assert sum(step.posterior.values()) == pytest.approx(1.0, abs=1e-9)


def test_a_budget_below_one_experiment_gives_no_steps_and_an_abstention() -> None:
    episode = run_episode(growth_env(1.4), RandomSelector(0), growth_settings(), seed=0)
    assert episode.steps == ()
    assert episode.decision is None


def test_the_selector_sees_a_fresh_pool_of_the_configured_size_and_the_growing_history() -> None:
    recorder = Recorder()
    run_episode(growth_env(6.0), recorder, growth_settings(5), seed=4)
    assert recorder.histories == [0, 1, 2, 3]
    assert all(len(pool) == 5 for pool in recorder.pools)
    assert recorder.pools[0] != recorder.pools[1]
    for pool in recorder.pools:
        for e in pool:
            assert isinstance(e, GrowthExperiment)
            assert 1.0 <= e.n0 <= 1000.0
            assert e.times == TIMES


def test_predator_prey_pools_use_the_predator_prey_ranges() -> None:
    recorder = Recorder()
    env = PredatorPrey(LotkaVolterra(1.0, 0.05, 0.02, 0.8), noise_std=0.3, budget=1.5, seed=1)
    settings = EpisodeSettings(predator_prey_library(), 0.3, TIMES, pool_size=6)
    episode = run_episode(env, recorder, settings, seed=2)
    assert len(episode.steps) == 1
    for e in recorder.pools[0]:
        assert isinstance(e, PredatorPreyExperiment)
        assert 1.0 <= e.prey0 <= 200.0
        assert 1.0 <= e.predator0 <= 200.0


def test_the_run_record_carries_settings_steps_and_the_decision() -> None:
    episode = run_episode(growth_env(3.0), RandomSelector(2), growth_settings(), seed=3)
    record = json.loads(episode.to_json())
    assert set(record) == {"schema", "label", "settings", "steps", "decision"}
    assert record["schema"] == 1
    assert record["settings"]["library"] == ["logistic", "gompertz"]
    assert record["settings"]["times"] == list(TIMES)
    assert record["settings"]["seed"] == 3
    first = record["steps"][0]
    assert set(first) == {"experiment", "observation", "spent", "posterior", "adequate"}
    observed = episode.steps[0].observation
    assert isinstance(observed, Observation)
    assert first["observation"]["values"] == list(observed.values)
    assert first["spent"] == 1.5
    assert record["decision"] == episode.decision


@given(trials=st.integers(1, 200), data=st.data())
def test_wilson_matches_scipy_and_is_symmetric(trials: int, data: st.DataObject) -> None:
    successes = data.draw(st.integers(0, trials))
    low, high = wilson_interval(successes, trials)
    reference = binomtest(successes, trials).proportion_ci(confidence_level=0.95, method="wilson")
    assert (low, high) == pytest.approx((reference.low, reference.high), abs=1e-9)
    mirrored = wilson_interval(trials - successes, trials)
    assert mirrored == pytest.approx((1.0 - high, 1.0 - low), abs=1e-12)
    assert 0.0 <= low <= successes / trials <= high <= 1.0


@pytest.mark.parametrize(("successes", "trials"), [(1, 0), (-1, 5), (6, 5)])
def test_wilson_rejects_impossible_counts(successes: int, trials: int) -> None:
    with pytest.raises(ValueError, match="successes"):
        wilson_interval(successes, trials)


def test_mean_interval_is_degenerate_for_constant_values_and_needs_two_values() -> None:
    assert mean_interval([2.0, 2.0, 2.0]) == pytest.approx((2.0, 2.0, 2.0))
    with pytest.raises(ValueError, match="two values"):
        mean_interval([1.0])
    with pytest.raises(ValueError, match="two values"):
        mean_interval([])


def test_mean_interval_matches_student_t_reference_and_wilson_endpoints_are_exact() -> None:
    values = [1.5, 3.0, 4.5, 6.0]
    mean, low, high = mean_interval(values)
    expected_mean = sum(values) / len(values)
    std = math.sqrt(sum((v - expected_mean) ** 2 for v in values) / (len(values) - 1))
    half = float(student_t.ppf(0.975, len(values) - 1)) * std / math.sqrt(len(values))
    assert (mean, low, high) == pytest.approx(
        (expected_mean, expected_mean - half, expected_mean + half), rel=1e-12
    )
    assert wilson_interval(0, 8)[0] == 0.0
    assert wilson_interval(8, 8)[1] == 1.0


def test_predator_prey_run_record_serialises_both_species() -> None:
    env = PredatorPrey(LotkaVolterra(1.0, 0.05, 0.02, 0.8), noise_std=0.3, budget=1.5, seed=1)
    episode_settings = EpisodeSettings(predator_prey_library(), 0.3, TIMES, pool_size=4)
    episode = run_episode(env, RandomSelector(0), episode_settings, seed=2)
    record = json.loads(episode.to_json())
    step = record["steps"][0]
    assert set(step["experiment"]) == {"prey0", "predator0", "times"}
    assert set(step["observation"]) == {"prey", "predator", "cost"}
    assert len(step["observation"]["prey"]) == len(TIMES)
    assert len(step["observation"]["predator"]) == len(TIMES)


def test_threshold_affects_decision_without_changing_steps() -> None:
    strict = EpisodeSettings(growth_library(), 0.3, TIMES, pool_size=4, threshold=1.01)
    permissive = EpisodeSettings(growth_library(), 0.3, TIMES, pool_size=4, threshold=0.1)
    first = run_episode(growth_env(3.0), RandomSelector(1), strict, seed=5)
    second = run_episode(growth_env(3.0), RandomSelector(1), permissive, seed=5)
    assert first.steps == second.steps
    assert first.decision is None
    assert second.decision in ("logistic", "gompertz")


def test_mismatched_environment_and_experiment_raises_type_error() -> None:
    with pytest.raises(TypeError, match="does not match"):
        _run(growth_env(5.0), PredatorPreyExperiment(10.0, 10.0, TIMES))
