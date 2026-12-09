from dataclasses import astuple

import pytest

from axiom.envs import (
    Gompertz,
    GrowthExperiment,
    HollingII,
    Law,
    Logistic,
    LotkaVolterra,
    Observation,
    PopulationGrowth,
    PredatorPrey,
    PredatorPreyExperiment,
    PredatorPreyObservation,
)
from axiom.hypotheses import Belief, decide, fit, growth_library, predator_prey_library

pytestmark = pytest.mark.xfail(strict=True, reason="pending: Milestone 2")

BIG_BUDGET = 1_000_000.0
TIMES = tuple(float(t) for t in range(1, 11))
LV = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
H2 = HollingII(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4)


def growth_data(
    law: Logistic | Gompertz, starts: tuple[float, ...], noise_std: float = 0.0, seed: int = 0
) -> list[tuple[GrowthExperiment, Observation]]:
    env = PopulationGrowth(law=law, noise_std=noise_std, budget=BIG_BUDGET, seed=seed)
    experiments = [GrowthExperiment(n0=n0, times=TIMES) for n0 in starts]
    return [(e, env.run(e)) for e in experiments]


def predator_prey_data(
    law: LotkaVolterra | HollingII,
    starts: tuple[tuple[float, float], ...],
    times: tuple[float, ...],
) -> list[tuple[PredatorPreyExperiment, PredatorPreyObservation]]:
    env = PredatorPrey(law=law, noise_std=0.0, budget=BIG_BUDGET, seed=0)
    experiments = [PredatorPreyExperiment(prey0=x, predator0=y, times=times) for x, y in starts]
    return [(e, env.run(e)) for e in experiments]


def test_libraries_hold_the_agreed_candidates() -> None:
    assert set(growth_library().names) == {"logistic", "gompertz"}
    assert len(growth_library().names) == 2
    assert set(predator_prey_library().names) == {"lotka_volterra", "holling_ii"}
    assert len(predator_prey_library().names) == 2


def test_fit_without_data_returns_uniform_prior() -> None:
    for library in (growth_library(), predator_prey_library()):
        belief = fit(library, [], noise_std=0.05)
        assert dict(belief.posterior) == pytest.approx({name: 0.5 for name in library.names})
        assert decide(belief) is None


def test_uninformative_data_keeps_prior_and_abstains() -> None:
    data = growth_data(Logistic(rate=1.0, capacity=100.0), (100.0,) * 5)
    belief = fit(growth_library(), data, noise_std=0.05)
    assert belief.posterior["logistic"] == pytest.approx(0.5, abs=1e-3)
    assert belief.posterior["gompertz"] == pytest.approx(0.5, abs=1e-3)
    assert decide(belief) is None
    for name in ("logistic", "gompertz"):
        law = belief.laws[name]
        assert isinstance(law, Logistic | Gompertz)
        assert law.capacity == pytest.approx(100.0, rel=1e-3)


def test_bic_penalty_separates_equally_good_fits() -> None:
    times = tuple(float(t) for t in range(1, 9))
    data = predator_prey_data(LV, ((40.0, 20.0),), times)
    belief = fit(predator_prey_library(), data, noise_std=0.05)
    assert belief.posterior["lotka_volterra"] == pytest.approx(0.8, abs=0.01)
    assert belief.posterior["holling_ii"] == pytest.approx(0.2, abs=0.01)
    assert decide(belief) is None


@pytest.mark.parametrize(
    ("truth", "name"),
    [
        (Logistic(rate=0.8, capacity=150.0), "logistic"),
        (Gompertz(rate=0.6, capacity=200.0), "gompertz"),
    ],
)
def test_noise_free_growth_data_identifies_law(truth: Logistic | Gompertz, name: str) -> None:
    belief = fit(growth_library(), growth_data(truth, (1.0, 10.0, 300.0)), noise_std=0.05)
    assert belief.posterior[name] > 0.999
    assert decide(belief) == name
    fitted = belief.laws[name]
    assert type(fitted) is type(truth)
    assert astuple(fitted) == pytest.approx(astuple(truth), rel=1e-3)


@pytest.mark.parametrize(("truth", "name"), [(LV, "lotka_volterra"), (H2, "holling_ii")])
def test_noise_free_predator_prey_data_identifies_law(
    truth: LotkaVolterra | HollingII, name: str
) -> None:
    starts = ((30.0, 10.0), (10.0, 30.0), (60.0, 5.0))
    belief = fit(predator_prey_library(), predator_prey_data(truth, starts, TIMES), noise_std=0.05)
    assert belief.posterior[name] > 0.999
    assert decide(belief) == name
    fitted = belief.laws[name]
    assert type(fitted) is type(truth)
    assert astuple(fitted) == pytest.approx(astuple(truth), rel=1e-2)


def test_fit_is_deterministic() -> None:
    data = growth_data(Gompertz(rate=0.6, capacity=200.0), (2.0, 50.0, 400.0), 0.3, seed=5)
    first = fit(growth_library(), data, noise_std=0.3)
    second = fit(growth_library(), data, noise_std=0.3)
    assert first == second
    assert sum(first.posterior.values()) == pytest.approx(1.0, abs=1e-12)


def test_decide_applies_threshold() -> None:
    laws: dict[str, Law] = {
        "logistic": Logistic(rate=1.0, capacity=100.0),
        "gompertz": Gompertz(rate=1.0, capacity=100.0),
    }
    confident = Belief(posterior={"logistic": 0.96, "gompertz": 0.04}, laws=laws)
    assert decide(confident) == "logistic"
    assert decide(confident, threshold=0.97) is None
    boundary = Belief(posterior={"logistic": 0.05, "gompertz": 0.95}, laws=laws)
    assert decide(boundary, threshold=0.95) == "gompertz"
    split = Belief(posterior={"logistic": 0.5, "gompertz": 0.5}, laws=laws)
    assert decide(split) is None
