from axiom.envs import GrowthExperiment, Logistic, Observation, PopulationGrowth, Richards
from axiom.eval import EpisodeSettings, run_episode
from axiom.eval.report import decision_at_budget, identification_cost
from axiom.hypotheses import Belief, decide, fit, growth_library
from axiom.select import RandomSelector

TIMES = (1.0, 2.0, 4.0, 6.0, 8.0, 10.0)


def observe(
    law: Logistic | Richards, starts: list[float], noise: float = 0.05
) -> list[tuple[GrowthExperiment, Observation]]:
    env = PopulationGrowth(law, noise_std=noise, budget=1e6, seed=4)
    return [(e, env.run(e)) for e in (GrowthExperiment(n, TIMES) for n in starts)]


def test_omitted_family_is_rejected_by_the_fit_screen() -> None:
    belief = fit(growth_library(), observe(Richards(1.0, 200.0, 5.0), [2.0, 20.0, 150.0]), 0.05)
    assert max(belief.posterior.values()) > 0.95
    assert not belief.adequate
    assert decide(belief) is None


def test_supported_law_passes_the_fit_screen() -> None:
    belief = fit(growth_library(), observe(Logistic(1.0, 200.0), [2.0, 20.0, 150.0]), 0.05)
    assert belief.adequate
    assert decide(belief) == "logistic"


def test_empty_data_and_explicit_beliefs_default_to_adequate() -> None:
    assert fit(growth_library(), [], 0.05).adequate
    assert Belief({"a": 1.0}, {}).adequate


def test_steps_record_the_screen_and_budget_slices_honor_it() -> None:
    settings = EpisodeSettings(growth_library(), 0.05, TIMES, 4)
    env = PopulationGrowth(Richards(1.0, 200.0, 5.0), noise_std=0.05, budget=12.0, seed=2)
    episode = run_episode(env, RandomSelector(1), settings, seed=2)
    assert episode.steps
    last = episode.steps[-1]
    assert not last.adequate
    assert episode.decision is None
    assert decision_at_budget(episode, last.spent, 0.95) is None
    assert identification_cost(episode, "logistic", 0.0) is None
    assert '"adequate": false' in episode.to_json()
