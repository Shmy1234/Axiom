import pytest
from hypothesis import given
from hypothesis import strategies as st

from axiom.envs import GrowthExperiment, Logistic, PredatorPreyExperiment
from axiom.hypotheses import Belief
from axiom.select import RandomSelector, SpaceFillingSelector
from axiom.select.space_filling import design_point

TIMES = (2.0, 4.0)
BELIEF = Belief(posterior={"logistic": 1.0}, laws={"logistic": Logistic(1.0, 100.0)})

growth_starts = st.lists(st.floats(1.0, 1000.0), min_size=1, max_size=12)
pp_pool = st.lists(st.tuples(st.floats(1.0, 200.0), st.floats(1.0, 200.0)), min_size=1, max_size=12)


def growth(starts: list[float]) -> list[GrowthExperiment]:
    return [GrowthExperiment(n0=n0, times=TIMES) for n0 in starts]


@given(starts=growth_starts, seed=st.integers(0, 1000))
def test_random_choice_is_in_range_and_repeatable(starts: list[float], seed: int) -> None:
    pool = growth(starts)
    one, two = RandomSelector(seed), RandomSelector(seed)
    sequence = [one.choose(pool, BELIEF, []) for _ in range(10)]
    assert sequence == [two.choose(pool, BELIEF, []) for _ in range(10)]
    assert all(0 <= i < len(pool) for i in sequence)


@pytest.mark.parametrize("selector", [RandomSelector(0), SpaceFillingSelector()])
def test_empty_pool_is_rejected(selector: RandomSelector | SpaceFillingSelector) -> None:
    with pytest.raises(ValueError, match="candidates"):
        selector.choose([], BELIEF, [])


@given(starts=growth_starts)
def test_space_filling_choice_is_in_range_and_pure(starts: list[float]) -> None:
    pool = growth(starts)
    history = growth([1.0, 1000.0])
    selector = SpaceFillingSelector()
    pick = selector.choose(pool, BELIEF, history)
    assert 0 <= pick < len(pool)
    assert selector.choose(pool, BELIEF, history) == pick


def test_ties_go_to_the_lowest_index() -> None:
    pool = growth([30.0, 30.0, 30.0])
    assert SpaceFillingSelector().choose(pool, BELIEF, growth([1.0])) == 0
    assert SpaceFillingSelector().choose(pool, BELIEF, []) == 0


def test_with_no_history_the_candidate_nearest_the_centre_wins_for_predator_prey() -> None:
    pool = [
        PredatorPreyExperiment(prey0=1.0, predator0=1.0, times=TIMES),
        PredatorPreyExperiment(prey0=14.0, predator0=14.0, times=TIMES),
        PredatorPreyExperiment(prey0=200.0, predator0=200.0, times=TIMES),
    ]
    assert SpaceFillingSelector().choose(pool, BELIEF, []) == 1


@given(pool=pp_pool, starts=growth_starts)
def test_design_coordinates_lie_in_the_unit_cube(
    pool: list[tuple[float, float]], starts: list[float]
) -> None:
    for prey0, predator0 in pool:
        point = design_point(PredatorPreyExperiment(prey0=prey0, predator0=predator0, times=TIMES))
        assert len(point) == 2
        assert all(0.0 <= c <= 1.0 for c in point)
    for e in growth(starts):
        point = design_point(e)
        assert len(point) == 1
        assert 0.0 <= point[0] <= 1.0


def test_design_coordinates_are_log_scaled() -> None:
    assert design_point(GrowthExperiment(n0=1.0, times=TIMES)) == (0.0,)
    assert design_point(GrowthExperiment(n0=1000.0, times=TIMES)) == pytest.approx((1.0,))
    assert design_point(GrowthExperiment(n0=10.0, times=TIMES)) == pytest.approx((1.0 / 3.0,))
    assert design_point(PredatorPreyExperiment(prey0=1.0, predator0=1.0, times=TIMES)) == (
        0.0,
        0.0,
    )
    assert design_point(
        PredatorPreyExperiment(prey0=200.0, predator0=200.0, times=TIMES)
    ) == pytest.approx((1.0, 1.0))


def test_single_candidate_pool_returns_zero_for_baseline_selectors() -> None:
    only = growth([42.0])
    assert RandomSelector(0).choose(only, BELIEF, []) == 0
    assert SpaceFillingSelector().choose(only, BELIEF, []) == 0
    assert SpaceFillingSelector().choose(only, BELIEF, only) == 0


def test_random_selector_differs_across_seeds() -> None:
    pool = growth([float(i) for i in range(1, 33)])
    first = [RandomSelector(1).choose(pool, BELIEF, []) for _ in range(12)]
    second = [RandomSelector(2).choose(pool, BELIEF, []) for _ in range(12)]
    assert first != second


def test_space_filling_maximises_minimum_distance_from_history() -> None:
    growth_pool = growth([1.2, 31.6, 950.0])
    assert SpaceFillingSelector().choose(growth_pool, BELIEF, growth([1.0, 1000.0])) == 1
    pp_history = [
        PredatorPreyExperiment(prey0=1.0, predator0=1.0, times=TIMES),
        PredatorPreyExperiment(prey0=1.0, predator0=200.0, times=TIMES),
    ]
    pp_candidates = [
        PredatorPreyExperiment(prey0=2.0, predator0=15.0, times=TIMES),
        PredatorPreyExperiment(prey0=200.0, predator0=14.0, times=TIMES),
    ]
    assert SpaceFillingSelector().choose(pp_candidates, BELIEF, pp_history) == 1
