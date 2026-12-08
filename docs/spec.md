# Axiom specification

Status: approved 2026-12-08 (PR #1). Scope of this version: the whole-project frame plus a detailed Milestone 1.

## Problem
Many equations explain the same observations, and fitting does not establish which law is correct. Experiments are costly and noisy, so a scientist must choose *which* experiment to run next, and should abstain when the evidence cannot separate the candidates.

## Users and workflow
A scientific-ML researcher defines (or picks) a controllable system, a measurement budget and a set of candidate laws. Axiom repeatedly proposes the next experiment, runs it against the environment, updates its belief over candidate laws, and finally reports the identified law with uncertainty, or abstains.

## Scope
- **Required core (CPU only):** synthetic dynamical-system environments with interventions, measurement costs and noise; candidate-law generation and fitting; budgeted experiment selection with abstention; held-out equation-family evaluation with seeds and confidence intervals.
- **First release:** Milestone 1 and 2 (environments + baseline experiment selectors), runnable from a clean checkout with `./verify --full`.
- **Later:** the cost-aware, structure-robust selection method; learned policies; visual reports; paper.

## Non-goals
Physical experiments; frontier-model training; claims beyond the tested domains and assumptions; a GUI before the core works.

## Milestone 1: controllable environment (this version's detailed scope)

### Functional requirements
- **FR-1 Environment.** A damped harmonic oscillator environment, `x'' = -k x - c x'`, with hidden stiffness `k > 0` and damping `c >= 0` set at construction, together with measurement noise standard deviation, total budget and random seed.
- **FR-2 Experiment.** An experiment sets initial position `x0` and velocity `v0`, each in [-10, 10], and a strictly increasing tuple of 1 to 50 measurement times, each in (0, 20].
- **FR-3 Observation.** Running an experiment returns the measured positions at the requested times: the true trajectory plus independent Gaussian noise with the configured standard deviation, and the experiment's cost.
- **FR-4 Cost and budget.** Cost = 1.0 per experiment + 0.1 per measurement. An experiment whose cost exceeds the remaining budget is refused with a budget error and charges nothing. The remaining budget is readable.
- **FR-5 Validation.** An invalid experiment (out-of-range values, empty, unsorted or duplicate times) is refused with an invalid-experiment error and charges nothing.
- **FR-6 Determinism.** The same constructor arguments and the same sequence of experiments produce bit-identical observations; a different seed produces different noise.

### Public interface (decision)
Module `axiom.envs` exports `DampedOscillator`, `Experiment`, `Observation`, `BudgetExceeded`, `InvalidExperiment`:
```
DampedOscillator(stiffness: float, damping: float, noise_std: float, budget: float, seed: int)
    .run(experiment: Experiment) -> Observation
    .remaining_budget -> float
Experiment(x0: float, v0: float, times: tuple[float, ...])          # immutable
Observation(values: tuple[float, ...], cost: float)                   # immutable
```

### Nonfunctional requirements
CPU only; the acceptance suite runs in under 10 seconds within 2 vCPU / 4 GB. Accuracy: noise-free observations within 1e-6 of the true trajectory.

### Success criteria (acceptance tests, `acceptance/test_environment.py`)
| Criterion | Test |
|---|---|
| Noise-free undamped values match known literals | `test_undamped_noise_free_matches_known_values` |
| Noise-free damped values match independently computed literals | `test_damped_noise_free_matches_reference` |
| Noise has the configured scale and no bias | `test_noise_is_unbiased_with_configured_scale` |
| Cost formula and budget accounting | `test_cost_and_remaining_budget` |
| Over-budget experiment refused without charge | `test_over_budget_refused_without_charge` |
| Invalid experiments refused without charge | `test_invalid_experiments_refused` |
| Same seed reproduces, different seed differs | `test_same_seed_reproduces_and_different_seed_differs` |

### Testing decisions
Seam: the public `axiom.envs` interface only. Expected values come from independent sources (closed form checked against a high-precision ODE integration at authoring time), never recomputed in the test by the same method. Implementers add their own unit and property tests in `tests/`.

## Research hypothesis (project level, refined in Milestone 3)
A cost-aware experiment-selection method that accounts for an inadequate hypothesis set recovers laws with fewer measurements than random, space-filling, query-by-committee and expected-information-gain baselines, and abstains correctly when the law is unidentifiable. Evaluation: held-out equation families, at least 10 seeds, 95% confidence intervals.

## Open questions
- Which further environments join Milestone 2 (e.g. logistic growth, Lotka-Volterra)?
- Should measurement cost depend on measurement time (late measurements cost more)?
