from collections import Counter

import pytest

from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    HollingII,
    Logistic,
    LotkaVolterra,
    PredatorPreyExperiment,
)
from axiom.hypotheses import Belief
from axiom.select import (
    ExpectedInformationGain,
    QueryByCommittee,
    RandomSelector,
    Selector,
    SpaceFillingSelector,
)

pytestmark = pytest.mark.xfail(strict=True, reason="pending: Milestone 2")

TIMES = (2.0, 4.0, 6.0, 8.0, 10.0)
GROWTH_BELIEF = Belief(
    posterior={"logistic": 0.5, "gompertz": 0.5},
    laws={
        "logistic": Logistic(rate=1.0, capacity=100.0),
        "gompertz": Gompertz(rate=1.0, capacity=100.0),
    },
)
PREDATOR_PREY_BELIEF = Belief(
    posterior={"lotka_volterra": 0.5, "holling_ii": 0.5},
    laws={
        "lotka_volterra": LotkaVolterra(
            prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8
        ),
        "holling_ii": HollingII(
            prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4
        ),
    },
)


def growth(*starts: float) -> list[GrowthExperiment]:
    return [GrowthExperiment(n0=n0, times=TIMES) for n0 in starts]


def test_random_selector_is_seeded_and_uniform() -> None:
    pool = growth(1.0, 10.0, 100.0, 1000.0)
    selector = RandomSelector(seed=3)
    picks = [selector.choose(pool, GROWTH_BELIEF, []) for _ in range(4000)]
    counts = Counter(picks)
    assert set(counts) == {0, 1, 2, 3}
    assert all(900 <= count <= 1100 for count in counts.values())

    def first_picks(seed: int) -> list[int]:
        fresh = RandomSelector(seed=seed)
        return [fresh.choose(pool, GROWTH_BELIEF, []) for _ in range(50)]

    assert first_picks(3) == picks[:50]
    assert first_picks(4) != picks[:50]


def test_space_filling_is_log_scaled_maximin() -> None:
    selector = SpaceFillingSelector()
    assert selector.choose(growth(500.0, 1.0, 800.0), GROWTH_BELIEF, growth(1000.0)) == 1
    assert selector.choose(growth(2.0, 10**1.5, 900.0), GROWTH_BELIEF, growth(1.0, 1000.0)) == 1
    assert selector.choose(growth(1.0, 10**1.5, 1000.0), GROWTH_BELIEF, []) == 1
    pool = [
        PredatorPreyExperiment(prey0=200.0, predator0=1.0, times=TIMES),
        PredatorPreyExperiment(prey0=200.0, predator0=200.0, times=TIMES),
        PredatorPreyExperiment(prey0=1.0, predator0=200.0, times=TIMES),
    ]
    history = [PredatorPreyExperiment(prey0=1.0, predator0=1.0, times=TIMES)]
    assert selector.choose(pool, PREDATOR_PREY_BELIEF, history) == 1


def assert_picks_most_discriminating(selector: Selector) -> None:
    assert selector.choose(growth(100.0, 30.0, 1.0, 5.0), GROWTH_BELIEF, []) == 2
    assert selector.choose(growth(5.0, 100.0, 30.0, 60.0), GROWTH_BELIEF, []) == 0


def test_query_by_committee_picks_largest_disagreement() -> None:
    assert_picks_most_discriminating(QueryByCommittee())


def test_expected_information_gain_picks_most_discriminating() -> None:
    assert_picks_most_discriminating(ExpectedInformationGain(noise_std=0.5, samples=256, seed=0))
