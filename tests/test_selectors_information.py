import math

import numpy as np
import pytest

from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    HollingII,
    Logistic,
    LotkaVolterra,
    PopulationGrowth,
    PredatorPrey,
    PredatorPreyExperiment,
)
from axiom.hypotheses import Belief, predict_log
from axiom.select import ExpectedInformationGain, QueryByCommittee
from axiom.select.information_gain import mutual_information

TIMES = (2.0, 4.0, 6.0)
LOGISTIC = Logistic(1.0, 100.0)
GOMPERTZ = Gompertz(1.0, 100.0)
LV = LotkaVolterra(1.0, 0.05, 0.02, 0.8)
H2 = HollingII(1.0, 0.05, 0.02, 0.5, 0.4)


def growth_belief(w: float = 0.5) -> Belief:
    return Belief(
        {"logistic": w, "gompertz": 1.0 - w}, {"logistic": LOGISTIC, "gompertz": GOMPERTZ}
    )


def growth(*starts: float) -> list[GrowthExperiment]:
    return [GrowthExperiment(n0=n0, times=TIMES) for n0 in starts]


def reference_logs(law: Logistic | Gompertz, n0: float) -> np.ndarray:
    env = PopulationGrowth(law=law, noise_std=0.0, budget=1e6, seed=0)
    return np.log(env.run(GrowthExperiment(n0=n0, times=TIMES)).values)


def test_predict_log_matches_the_noise_free_environment() -> None:
    assert predict_log(LOGISTIC, growth(7.0)[0]) == pytest.approx(
        reference_logs(LOGISTIC, 7.0), rel=1e-9
    )
    experiment = PredatorPreyExperiment(prey0=30.0, predator0=10.0, times=TIMES)
    observed = PredatorPrey(law=H2, noise_std=0.0, budget=1e6, seed=0).run(experiment)
    expected = np.log(observed.prey + observed.predator)
    assert predict_log(H2, experiment) == pytest.approx(expected, rel=1e-8)


def test_query_by_committee_scores_by_weighted_variance_of_log_predictions() -> None:
    pool = growth(100.0, 30.0, 1.0, 5.0)
    gaps = [
        float(np.sum((reference_logs(LOGISTIC, e.n0) - reference_logs(GOMPERTZ, e.n0)) ** 2))
        for e in pool
    ]
    assert QueryByCommittee().choose(pool, growth_belief(0.5), []) == int(np.argmax(gaps))
    assert gaps[0] == pytest.approx(0.0, abs=1e-12)


def test_query_by_committee_ties_and_empty_committee_go_to_the_lowest_index() -> None:
    assert QueryByCommittee().choose(growth(100.0, 100.0), growth_belief(), []) == 0
    assert QueryByCommittee().choose(growth(5.0, 1.0), Belief({"logistic": 0.5}, {}), []) == 0
    single = Belief({"logistic": 1.0}, {"logistic": LOGISTIC})
    assert QueryByCommittee().choose(growth(5.0, 1.0), single, []) == 0


def test_query_by_committee_ignores_laws_without_weight() -> None:
    belief = Belief(
        {"logistic": 1.0, "gompertz": 0.0}, {"logistic": LOGISTIC, "gompertz": GOMPERTZ}
    )
    assert QueryByCommittee().choose(growth(1.0, 5.0), belief, []) == 0


def test_query_by_committee_handles_predator_prey_pools() -> None:
    belief = Belief(
        {"lotka_volterra": 0.5, "holling_ii": 0.5}, {"lotka_volterra": LV, "holling_ii": H2}
    )
    pool = [
        PredatorPreyExperiment(prey0=x, predator0=y, times=TIMES)
        for x, y in ((40.0, 20.0), (10.0, 30.0), (100.0, 5.0))
    ]
    assert 0 <= QueryByCommittee().choose(pool, belief, []) < 3


def far_apart() -> np.ndarray:
    return np.array([[0.0, 0.0], [50.0, 50.0]])


def standard_normal(samples: int, laws: int = 2, dim: int = 2) -> np.ndarray:
    return np.random.default_rng(0).standard_normal((laws, samples, dim))


def test_mutual_information_is_zero_for_one_law_or_identical_laws() -> None:
    noise = standard_normal(64)
    assert mutual_information(np.array([[1.0, 2.0]]), np.array([1.0]), 0.5, noise[:1]) == 0.0
    same = np.array([[1.0, 2.0], [1.0, 2.0]])
    assert mutual_information(same, np.array([0.5, 0.5]), 0.5, noise) == pytest.approx(
        0.0, abs=1e-12
    )


@pytest.mark.parametrize("weight", [0.5, 0.9, 0.2])
def test_mutual_information_of_separable_laws_is_the_prior_entropy(weight: float) -> None:
    weights = np.array([weight, 1.0 - weight])
    entropy = -float(np.sum(weights * np.log(weights)))
    score = mutual_information(far_apart(), weights, 0.5, standard_normal(256))
    assert score == pytest.approx(entropy, abs=1e-6)


def test_mutual_information_never_exceeds_the_prior_entropy_and_grows_with_separation() -> None:
    noise = standard_normal(512, dim=1)
    weights = np.array([0.5, 0.5])
    scores = [
        mutual_information(np.array([[0.0], [gap]]), weights, 1.0, noise) for gap in (0.1, 1.0, 3.0)
    ]
    assert scores == sorted(scores)
    assert all(0.0 <= s <= math.log(2.0) + 1e-9 for s in scores)


def test_expected_information_gain_is_seeded_and_a_pure_function_of_its_calls() -> None:
    pool = growth(100.0, 30.0, 1.0, 5.0)

    def run(seed: int) -> list[int]:
        selector = ExpectedInformationGain(noise_std=0.5, samples=64, seed=seed)
        return [selector.choose(pool, growth_belief(), []) for _ in range(5)]

    assert run(1) == run(1)
    assert all(0 <= i < len(pool) for i in run(2))


def test_expected_information_gain_without_a_committee_picks_the_first_candidate() -> None:
    selector = ExpectedInformationGain(noise_std=0.5, samples=8, seed=0)
    assert selector.choose(growth(5.0, 1.0), Belief({"logistic": 0.5}, {}), []) == 0


def test_expected_information_gain_rejects_bad_settings() -> None:
    with pytest.raises(ValueError, match="noise_std"):
        ExpectedInformationGain(noise_std=0.0, samples=8, seed=0)
    with pytest.raises(ValueError, match="noise_std"):
        ExpectedInformationGain(noise_std=-0.5, samples=8, seed=0)
    with pytest.raises(ValueError, match="noise_std"):
        ExpectedInformationGain(noise_std=math.nan, samples=8, seed=0)
    with pytest.raises(ValueError, match="noise_std"):
        ExpectedInformationGain(noise_std=math.inf, samples=8, seed=0)
    with pytest.raises(ValueError, match="samples"):
        ExpectedInformationGain(noise_std=0.5, samples=0, seed=0)
    with pytest.raises(ValueError, match="samples"):
        ExpectedInformationGain(noise_std=0.5, samples=-4, seed=0)


@pytest.mark.parametrize(
    "selector",
    [QueryByCommittee(), ExpectedInformationGain(noise_std=0.5, samples=8, seed=0)],
)
def test_information_selectors_reject_empty_candidate_pools(
    selector: QueryByCommittee | ExpectedInformationGain,
) -> None:
    with pytest.raises(ValueError, match="candidates"):
        selector.choose([], growth_belief(), [])


def test_query_by_committee_handles_asymmetric_weights_and_single_candidate() -> None:
    pool = growth(100.0, 5.0)
    assert QueryByCommittee().choose(pool, growth_belief(0.9), []) == 1
    assert QueryByCommittee().choose(growth(5.0), growth_belief(0.5), []) == 0


def test_mutual_information_decreases_as_observation_noise_grows() -> None:
    noise = standard_normal(512, dim=1)
    means = np.array([[0.0], [2.0]])
    weights = np.array([0.5, 0.5])
    scores = [mutual_information(means, weights, std, noise) for std in (0.3, 1.0, 4.0)]
    assert scores[0] > scores[1] > scores[2] > 0.0


def test_expected_information_gain_handles_predator_prey_and_single_law_belief() -> None:
    selector = ExpectedInformationGain(noise_std=0.3, samples=16, seed=3)
    belief = Belief(
        {"lotka_volterra": 0.5, "holling_ii": 0.5}, {"lotka_volterra": LV, "holling_ii": H2}
    )
    pool = [
        PredatorPreyExperiment(prey0=40.0, predator0=20.0, times=TIMES),
        PredatorPreyExperiment(prey0=100.0, predator0=5.0, times=TIMES),
    ]
    assert selector.choose(pool, belief, []) in (0, 1)
    single = Belief({"logistic": 1.0}, {"logistic": LOGISTIC})
    assert selector.choose(growth(100.0, 5.0), single, []) == 0
