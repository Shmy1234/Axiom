import pytest

from axiom.envs import GrowthExperiment, Logistic, Observation, PopulationGrowth, Richards
from axiom.eval.benchmark import CONFIGS, SELECTOR_NAMES, make_selector
from axiom.hypotheses import Belief, fit, growth_library
from axiom.select import QueryByCommittee, ResidualSelector

TIMES = (1.0, 2.0, 4.0, 6.0, 8.0, 10.0)
POOL = [GrowthExperiment(n, TIMES) for n in (1.0, 5.0, 40.0, 150.0)]


def observe(
    law: Logistic | Richards, starts: list[float]
) -> list[tuple[GrowthExperiment, Observation]]:
    env = PopulationGrowth(law, noise_std=0.05, budget=1e6, seed=4)
    return [(e, env.run(e)) for e in (GrowthExperiment(n, TIMES) for n in starts)]


def test_fit_records_one_residual_per_experiment() -> None:
    data = observe(Logistic(1.0, 200.0), [2.0, 150.0])
    belief = fit(growth_library(), data, 0.05)
    assert len(belief.residuals) == 2
    assert all(r >= 0.0 for r in belief.residuals)
    assert fit(growth_library(), [], 0.05).residuals == ()


def test_misfit_sends_the_next_experiment_to_the_worst_region() -> None:
    belief = Belief({"logistic": 1.0}, {}, False, (0.5, 400.0))
    history = [GrowthExperiment(1.2, TIMES), GrowthExperiment(140.0, TIMES)]
    assert ResidualSelector().choose(POOL, belief, history) == 3


def test_noise_level_residuals_fall_back_to_committee() -> None:
    data = observe(Logistic(1.0, 200.0), [2.0, 150.0])
    belief = fit(growth_library(), data, 0.05)
    history = [e for e, _ in data]
    assert ResidualSelector().choose(POOL, belief, history) == QueryByCommittee().choose(
        POOL, belief, history
    )


def test_empty_history_recovers_through_the_fallback() -> None:
    belief = fit(growth_library(), [], 0.05)
    assert ResidualSelector().choose(POOL, belief, []) == 0


def test_invalid_inputs_are_rejected() -> None:
    belief = Belief({"logistic": 1.0}, {}, True, (1.0,))
    with pytest.raises(ValueError, match="candidates"):
        ResidualSelector().choose([], belief, [GrowthExperiment(1.0, TIMES)])
    with pytest.raises(ValueError, match="residuals"):
        ResidualSelector().choose(POOL, belief, [])


def test_residual_policy_is_opt_in_and_compared_on_the_default_seeds() -> None:
    assert "residual" not in SELECTOR_NAMES
    assert CONFIGS["demo"].selectors == SELECTOR_NAMES
    paired = CONFIGS["demo_residual"]
    assert "residual" in paired.selectors
    assert "expected_information_gain" in paired.selectors
    assert paired.seeds == CONFIGS["demo"].seeds
    assert paired.budgets == CONFIGS["demo"].budgets
    assert isinstance(make_selector("residual", paired, 0), ResidualSelector)
    with pytest.raises(ValueError, match="selector"):
        make_selector("nope", paired, 0)
