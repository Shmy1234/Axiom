import math
from typing import Any

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    Logistic,
    Observation,
    PopulationGrowth,
)
from axiom.hypotheses import Belief, decide, fit, growth_library
from axiom.hypotheses.belief import bic_posterior

TIMES = (1.0, 2.0, 4.0, 6.0, 8.0, 10.0)
BOUNDS = {"rate": (0.01, 10.0), "capacity": (1.0, 10000.0)}

truth = st.one_of(
    st.builds(Logistic, st.floats(0.3, 1.5), st.floats(50.0, 500.0)),
    st.builds(Gompertz, st.floats(0.3, 1.5), st.floats(50.0, 500.0)),
)
starts = st.lists(st.floats(1.0, 1000.0), min_size=1, max_size=4)


Data = list[tuple[GrowthExperiment, Observation]]


def data_for(law: Logistic | Gompertz, n0s: list[float], noise: float, seed: int) -> Data:
    env = PopulationGrowth(law=law, noise_std=noise, budget=1e6, seed=seed)
    experiments = [GrowthExperiment(n0=n0, times=TIMES) for n0 in n0s]
    return [(e, env.run(e)) for e in experiments]


@given(law=truth, n0s=starts, seed=st.integers(0, 50))
@settings(max_examples=15, deadline=None)
def test_posterior_is_a_distribution_and_fits_respect_bounds(
    law: Logistic | Gompertz, n0s: list[float], seed: int
) -> None:
    belief = fit(growth_library(), data_for(law, n0s, 0.2, seed), noise_std=0.2)
    assert sum(belief.posterior.values()) == pytest.approx(1.0, abs=1e-12)
    assert all(p >= 0.0 for p in belief.posterior.values())
    for fitted in belief.laws.values():
        assert isinstance(fitted, Logistic | Gompertz)
        assert BOUNDS["rate"][0] <= fitted.rate <= BOUNDS["rate"][1]
        assert BOUNDS["capacity"][0] <= fitted.capacity <= BOUNDS["capacity"][1]


@given(law=truth, seed=st.integers(0, 50))
@settings(max_examples=10, deadline=None)
def test_data_order_does_not_change_the_belief(law: Logistic | Gompertz, seed: int) -> None:
    data = data_for(law, [2.0, 40.0, 700.0], 0.2, seed)
    forward = fit(growth_library(), data, noise_std=0.2)
    backward = fit(growth_library(), data[::-1], noise_std=0.2)
    assert dict(backward.posterior) == pytest.approx(dict(forward.posterior), abs=1e-4)


def test_posterior_follows_the_bic_formula_from_independent_residuals() -> None:
    data = data_for(Gompertz(0.6, 200.0), [2.0, 60.0], 0.3, 3)
    belief = fit(growth_library(), data, noise_std=0.3)
    n = sum(len(obs.values) for _, obs in data)
    logw = {}
    for name, law in belief.laws.items():
        assert isinstance(law, Logistic | Gompertz)
        env = PopulationGrowth(law=law, noise_std=0.0, budget=1e6, seed=0)
        rss = sum(
            float(np.sum((np.log(obs.values) - np.log(env.run(e).values)) ** 2)) for e, obs in data
        )
        logw[name] = -rss / (2 * 0.3**2) - 0.5 * 2 * math.log(n)
    top = max(logw.values())
    total = sum(math.exp(v - top) for v in logw.values())
    expected = {k: math.exp(v - top) / total for k, v in logw.items()}
    assert dict(belief.posterior) == pytest.approx(expected, abs=1e-5)


@pytest.mark.parametrize("noise_std", [0.0, -0.1, math.nan, math.inf])
def test_assumed_noise_must_be_positive_and_finite(noise_std: float) -> None:
    with pytest.raises(ValueError, match="noise_std"):
        fit(growth_library(), [], noise_std=noise_std)


def test_belief_is_immutable_and_decision_needs_a_named_law() -> None:
    belief = fit(growth_library(), [], noise_std=0.1)
    mutable: Any = belief.posterior
    with pytest.raises(TypeError):
        mutable["logistic"] = 1.0
    assert decide(belief, threshold=0.5) == "logistic"


def test_decide_handles_empty_posterior_and_threshold_boundary() -> None:
    assert decide(Belief({}, {}), threshold=0.5) is None
    boundary = Belief({"logistic": 0.95, "gompertz": 0.05}, {})
    assert decide(boundary, threshold=0.95) == "logistic"
    assert decide(boundary, threshold=0.9501) is None


def test_bic_posterior_penalises_extra_parameters_and_stays_numerically_stable() -> None:
    equal = bic_posterior({"a": 1.0, "b": 1.0}, {"a": 2, "b": 4}, values=20, noise_std=0.3)
    assert equal["a"] > equal["b"]
    assert equal["a"] / equal["b"] == pytest.approx(20.0, rel=1e-12)
    extreme = bic_posterior({"a": 0.01, "b": 1e6}, {"a": 2, "b": 2}, values=10, noise_std=0.1)
    assert extreme["a"] == pytest.approx(1.0, abs=1e-12)
    assert extreme["b"] == 0.0
