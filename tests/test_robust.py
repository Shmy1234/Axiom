from math import exp

from axiom.envs import GrowthExperiment, Logistic, Observation, PopulationGrowth, Richards
from axiom.eval.benchmark import CONFIGS, make_selector
from axiom.eval.episode import run_episode
from axiom.eval.model import EpisodeSettings
from axiom.eval.report import decision_at_budget
from axiom.hypotheses import Belief, growth_library, predict_log
from axiom.select import RobustSelector


def test_price_breaks_equal_information_tie() -> None:
    pool = [GrowthExperiment(10, times) for times in ((1.0, 2.0), (2.0,))]
    assert RobustSelector().choose(pool, Belief({}, {}), []) == 1


def test_held_out_growth_and_budget_replay() -> None:
    config = CONFIGS["demo_robust"]
    selector = make_selector("robust", config, 5)
    settings = EpisodeSettings(growth_library(), 0.01, config.times, 32)
    env = PopulationGrowth(Richards(0.5, 200.0, 3.0), 0.01, 9.0, 8)
    episode = run_episode(env, selector, settings, 7)
    assert episode.steps[-1].spent <= 9.0 + 1e-9
    assert episode.decision is decision_at_budget(episode, 9.0, 0.95) is None
    assert not episode.steps[-1].adequate
    assert "richards" not in settings.library.names


def test_time_bias_rejects_coherent_errors_but_accepts_balanced_errors() -> None:
    law = Logistic(0.5, 200.0)
    e = GrowthExperiment(10.0, (1.0, 2.0, 3.0, 4.0, 5.0))
    values = [exp(v) for v in predict_log(law, e)]
    belief = Belief({"logistic": 1.0}, {"logistic": law})
    high = Observation((values[0] * exp(0.2), *values[1:]), 1.5)
    low = Observation((values[0] * exp(-0.2), *values[1:]), 1.5)
    policy = RobustSelector()
    assert policy.screen(belief, [(e, high), (e, low)] * 2, 0.1)
    assert not policy.screen(belief, [(e, high)] * 4, 0.1)


def test_short_schedule_can_use_remaining_budget() -> None:
    e = GrowthExperiment(10.0, CONFIGS["demo"].times)
    policy = RobustSelector()
    assert policy.affordable([e], 1.3) == [GrowthExperiment(10.0, (2.0, 6.0, 10.0))]
    assert not policy.affordable([e], 1.29)


def test_comparison_changes_only_name_and_selectors() -> None:
    from dataclasses import replace

    original = CONFIGS["demo_residual"]
    assert CONFIGS["demo_robust"] == replace(
        original, name="demo_robust", selectors=(*original.selectors, "robust")
    )
