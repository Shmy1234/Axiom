import time

import pytest

from axiom.envs import (
    HollingII,
    LotkaVolterra,
    PredatorPrey,
    PredatorPreyExperiment,
    PredatorPreyObservation,
)
from axiom.hypotheses import decide, fit, predator_prey_library

LV = LotkaVolterra(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.8)
H2 = HollingII(prey_growth=1.0, predation=0.05, conversion=0.02, predator_death=0.5, handling=0.4)
TIMES = (2.0, 4.0, 6.0, 8.0, 10.0)
Data = list[tuple[PredatorPreyExperiment, PredatorPreyObservation]]


def noisy_data(law: LotkaVolterra | HollingII, noise: float, seed: int, runs: int = 3) -> Data:
    env = PredatorPrey(law=law, noise_std=noise, budget=1e6, seed=seed)
    starts = ((30.0, 10.0), (10.0, 30.0), (60.0, 5.0), (20.0, 20.0))[:runs]
    experiments = [PredatorPreyExperiment(prey0=x, predator0=y, times=TIMES) for x, y in starts]
    return [(e, env.run(e)) for e in experiments]


def test_library_holds_lotka_volterra_and_holling_ii_with_a_bounded_handling_time() -> None:
    library = predator_prey_library()
    assert library.names == ("lotka_volterra", "holling_ii")
    holling = library.candidates[1]
    assert holling.bounds[4][0] == 0.1


def test_fit_is_deterministic_and_posterior_normalised() -> None:
    data = noisy_data(H2, 0.3, 4, runs=2)
    first = fit(predator_prey_library(), data, noise_std=0.3)
    assert first == fit(predator_prey_library(), data, noise_std=0.3)
    assert sum(first.posterior.values()) == pytest.approx(1.0, abs=1e-12)


def test_fitted_handling_time_respects_its_lower_bound() -> None:
    belief = fit(predator_prey_library(), noisy_data(LV, 0.05, 1), noise_std=0.05)
    law = belief.laws["holling_ii"]
    assert isinstance(law, HollingII)
    assert law.handling >= 0.1


def test_noisy_data_from_holling_ii_is_not_claimed_for_lotka_volterra() -> None:
    belief = fit(predator_prey_library(), noisy_data(H2, 0.05, 2), noise_std=0.05)
    assert decide(belief) in ("holling_ii", None)


def test_refit_of_a_three_experiment_dataset_is_fast() -> None:
    data = noisy_data(H2, 0.3, 7)
    began = time.perf_counter()
    fit(predator_prey_library(), data, noise_std=0.3)
    assert time.perf_counter() - began < 20.0


def test_empty_predator_prey_data_returns_uniform_prior_and_abstains() -> None:
    belief = fit(predator_prey_library(), [], noise_std=0.3)
    assert dict(belief.posterior) == pytest.approx({"lotka_volterra": 0.5, "holling_ii": 0.5})
    assert dict(belief.laws) == {}
    assert decide(belief) is None
