# Axiom specification

Status: Milestone 1 approved 2026-12-08 (PR #1); Milestone 2 approved 2026-12-08. Scope of this version: the whole-project frame plus detailed Milestones 1 and 2.

## Problem
Many equations explain the same observations, and fitting does not establish which law is correct. Experiments are costly and noisy, so a scientist must choose *which* experiment to run next, and should abstain when the evidence cannot separate the candidates.

## Users and workflow
A scientific-ML researcher defines (or picks) a controllable system, a measurement budget and a set of candidate laws. Axiom repeatedly proposes the next experiment, runs it against the environment, updates its belief over candidate laws, and finally reports the identified law with uncertainty, or abstains.

## Scope
- **Required core (CPU only):** synthetic dynamical-system environments with interventions, measurement costs and noise; candidate-law generation and fitting; budgeted experiment selection with abstention; held-out equation-family evaluation with seeds and confidence intervals.
- **First release:** Milestone 1 and 2 (environments + baseline experiment selectors), runnable from a clean checkout with `./verify --full`.
- **Later:** Milestone 3 (time-dependent measurement cost and the cost-aware, structure-robust selection method); a static replay viewer for recorded runs (separate ticket); learned policies; paper.

## Non-goals
Physical experiments; frontier-model training; claims beyond the tested domains and assumptions; a GUI before the core works.

## Milestone 1: controllable environment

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

## Milestone 2: competing laws and baseline experiment selection

Status: approved 2026-12-08.

Milestone 2 turns the single environment into the full discovery loop on two new domains: hidden laws, a fixed library of competing candidate laws per domain, fitting with a posterior over laws, four baseline selectors, a decision that may abstain, and a seeded evaluation with confidence intervals. All observations are synthetic simulation. Time-dependent measurement cost and the cost-aware selector belong to Milestone 3; the replay viewer is a separate ticket that consumes the run records defined here.

### Laws
Each environment hides one law with its parameters (all finite and > 0). Development laws form the candidate library; held-out laws are only ever ground truth, never candidates.

| Domain | Law | Dynamics | Role |
|---|---|---|---|
| Growth | Logistic(r, K) | N' = r N (1 - N/K) | development |
| Growth | Gompertz(r, K) | N' = r N ln(K/N) | development |
| Growth | Richards(r, K, theta) | N' = (r/theta) N (1 - (N/K)^theta) | held-out |
| Predator-prey | LotkaVolterra(a, b, d, g) | x' = a x - b x y, y' = d x y - g y | development |
| Predator-prey | HollingII(a, b, d, g, h) | x' = a x - b x y / (1 + b h x), y' = d x y / (1 + b h x) - g y | development |
| Predator-prey | HollingIII(a, b, d, g, h) | x' = a x - b x^2 y / (1 + b h x^2), y' = d x^2 y / (1 + b h x^2) - g y | held-out |

Parameter names: r rate, K capacity, theta shape; a prey growth, b predation, d conversion, g predator death, h handling time; x prey, y predator. Richards with theta = 1 is the logistic law and tends to Gompertz as theta tends to 0, so it sits between and beyond the development laws.

### Functional requirements
Environments (`axiom.envs`)
- **FR-7 Growth environment.** `PopulationGrowth` is constructed with a growth law, a noise standard deviation, a total budget and a seed. An experiment sets the initial population `n0` in [1, 1000] and the measurement times; the observation is the population at each time.
- **FR-8 Predator-prey environment.** `PredatorPrey` is constructed with a predator-prey law, a noise standard deviation, a total budget and a seed. An experiment sets `prey0` and `predator0`, each in [1, 200], and the measurement times; the observation is the prey and predator populations at each time.
- **FR-9 Shared contract.** Measurement times follow FR-2 (strictly increasing, 1 to 50 of them, each in (0, 20]). Cost, budget refusal, validation and determinism follow FR-4 to FR-6: cost = 1.0 per experiment + 0.1 per measurement time (one predator-prey measurement time yields both species and counts once). Laws reject non-positive or non-finite parameters with a value error at construction.
- **FR-10 Multiplicative noise.** Each measured value is `true * exp(e)` with `e` drawn independently from N(0, noise_std^2), so populations are never negative and the error is relative. With noise_std = 0 the observation is the true solution within 1e-6 relative.

Hypotheses (`axiom.hypotheses`)
- **FR-11 Libraries.** The growth library holds logistic and Gompertz; the predator-prey library holds Lotka-Volterra and Holling type II. Each candidate has a name, its parameters and fitting bounds (table below). The Holling type II handling time is bounded below by 0.1 so that Holling II does not contain Lotka-Volterra as a special case.
- **FR-12 Fitting.** For each candidate, fit its parameters within their bounds by least squares on log values: minimize RSS = sum over all observed values of (ln observed - ln predicted)^2. The fit must reach the global minimum on the acceptance cases (multi-start from fixed points is allowed) and is deterministic: the same data gives an identical belief.
- **FR-13 Posterior over laws.** With n the number of observed scalar values (each species counts), k a law's number of parameters and sigma the assumed measurement noise supplied by the caller, each law's log weight is ln prior - RSS / (2 sigma^2) - (k / 2) ln n (a BIC approximation of the evidence). The prior is uniform; the posterior is the normalized weights. With no data the posterior equals the prior.
- **FR-14 Decision.** The decision names the law with the highest posterior if that posterior is at least the threshold (default 0.95) and abstains otherwise. A named law comes with its posterior probability and fitted parameters.

Selectors (`axiom.select`)
- **FR-15 Selector contract.** A selector receives a finite pool of candidate experiments, the current belief and the experiments already run, and returns the index of one candidate. It never sees the environment. Ties go to the lowest index. Any randomness comes from a generator seeded at construction.
- **FR-16 Random.** Picks uniformly from the pool.
- **FR-17 Space-filling.** Maps each experiment to design coordinates in [0, 1]^d: each initial population v becomes ln(v / lo) / ln(hi / lo) over its legal range [lo, hi]. Picks the candidate whose smallest Euclidean distance to the experiments already run is largest (maximin); with none run, the candidate nearest the centre of the design space.
- **FR-18 Query-by-committee.** The committee is the fitted candidate laws. A candidate's score is the posterior-weighted variance of the committee's log predictions at the candidate's times, summed over values: sum over laws of w_L * ||mu_L - mu_bar||^2 with mu_bar = sum of w_L * mu_L. Picks the highest score.
- **FR-19 Expected information gain.** Scores a candidate by the mutual information between the law identity and the experiment's outcome under the current belief (fitted laws as point predictions, Gaussian noise of the assumed sigma on log values), estimated by Monte Carlo with a fixed number of samples per law. Picks the highest score.

Episodes and evaluation (`axiom.eval`)
- **FR-20 Episode.** Given an environment, a selector, settings (library, assumed noise sigma, measurement times, pool size, threshold) and a seed, repeat until the remaining budget cannot pay for one more experiment: draw a pool of candidates (initial populations log-uniform over their legal ranges, all using the settings' measurement times) from a generator seeded by the episode seed; let the selector choose; run the experiment; refit. Each step records the experiment, the observation, the cost spent so far and the posterior. The final decision applies FR-14 to the last belief. There is no early stopping, so the prefix of a trace up to cost B is the run that a budget of B would have produced, and one episode yields the whole accuracy-versus-budget curve.
- **FR-21 Run record.** An episode serializes to JSON with the keys `schema` (version), `label` (`synthetic simulation`), `settings`, `steps` and `decision`. Equal inputs give byte-identical JSON. This record is the input of the later replay viewer.
- **FR-22 Statistics.** A Wilson score 95% interval for proportions and a Student-t 95% interval for means.
- **FR-23 Benchmark command.** A command runs a named configuration (`smoke` or `full`, see the evaluation protocol) and writes a report with one row per (domain, selector, truth kind, budget): episodes, correct, abstained, wrong, rate and its 95% interval, plus one run record per episode. A development-law episode is correct when it names the true law; a held-out-law episode is correct when it abstains. Every report carries the label `synthetic simulation`.

### Fitting bounds and ground-truth ranges (proposed, see Open questions)
| Parameter | Fitting bounds | Development truth range | Held-out truth range |
|---|---|---|---|
| r (growth rate) | [0.01, 10] | [0.3, 1.5] | [0.3, 1.5] |
| K (capacity) | [1, 10000] | [50, 500] | [50, 500] |
| theta (Richards shape) | not fitted | not used | [3, 5] |
| a, g (prey growth, predator death) | [0.01, 10] | a in [0.5, 1.5], g in [0.3, 1.0] | same |
| b, d (predation, conversion; type II) | [1e-4, 1] | b in [0.02, 0.08], d in [0.01, 0.04] | not used |
| b, d (type III) | not fitted | not used | b in [0.001, 0.004], d in [0.0005, 0.002] |
| h (handling time) | [0.1, 10] | [0.3, 1.0] | [0.3, 1.0] |

Ground-truth parameters are drawn uniformly from these ranges by the benchmark, from a generator seeded by the episode seed.

### Public interface (decision)
```
axiom.envs (adds; laws and experiments are immutable values)
  Logistic(rate, capacity)   Gompertz(rate, capacity)   Richards(rate, capacity, shape)
  LotkaVolterra(prey_growth, predation, conversion, predator_death)
  HollingII(prey_growth, predation, conversion, predator_death, handling)
  HollingIII(prey_growth, predation, conversion, predator_death, handling)
  PopulationGrowth(law, noise_std, budget, seed)   .run(GrowthExperiment) -> Observation
  PredatorPrey(law, noise_std, budget, seed)       .run(PredatorPreyExperiment) -> PredatorPreyObservation
      both also: .remaining_budget -> float; errors BudgetExceeded, InvalidExperiment
  GrowthExperiment(n0, times)      PredatorPreyExperiment(prey0, predator0, times)
  PredatorPreyObservation(prey: tuple[float, ...], predator: tuple[float, ...], cost)

axiom.hypotheses
  growth_library() -> Library      predator_prey_library() -> Library      Library.names -> tuple[str, ...]
  fit(library, data: sequence of (experiment, observation), noise_std) -> Belief
  Belief(posterior: name -> probability, laws: name -> fitted law)          (immutable)
  decide(belief, threshold=0.95) -> str | None                               (None = abstain)

axiom.select
  Selector: .choose(candidates, belief, history) -> int
  RandomSelector(seed)  SpaceFillingSelector()  QueryByCommittee()  ExpectedInformationGain(noise_std, samples, seed)

axiom.eval
  EpisodeSettings(library, noise_std, times, pool_size, threshold=0.95)
  run_episode(environment, selector, settings, seed) -> Episode
  Episode.steps -> tuple[Step, ...]   Episode.decision -> str | None   Episode.to_json() -> str
  Step(experiment, observation, spent, posterior)
  wilson_interval(successes, trials) -> (low, high)      mean_interval(values) -> (mean, low, high)
  command: python -m axiom.eval {smoke|full} --out DIR   writes DIR/report.json and DIR/episodes/
```
Law names: `logistic`, `gompertz`, `richards`, `lotka_volterra`, `holling_ii`, `holling_iii`. Report row fields: `domain`, `selector`, `truth_kind` (`development` or `held_out`), `budget`, `episodes`, `correct`, `abstained`, `wrong`, `rate`, `ci_low`, `ci_high`. Selector names: `random`, `space_filling`, `query_by_committee`, `expected_information_gain`.

### Nonfunctional requirements
CPU only, within 2 vCPU / 4 GB RAM / 10 GB disk, no new dependencies (NumPy and SciPy). Targets, to be measured and reported by the implementing tickets: the Milestone 2 acceptance suite under 120 seconds and the smoke benchmark under 60 seconds in CI; the full benchmark under 3 hours on 2 vCPU with peak memory under 1 GB. A naive authoring prototype (one ODE solve per experiment per residual evaluation) took 7 to 50 seconds for a three-experiment predator-prey episode, so predator-prey refits need batched integration and warm starts to meet these targets (estimate, not a measurement of the implementation). Noise-free observations within 1e-6 relative of the true solution. All randomness flows from seeds; no global random state.

### Success criteria (acceptance tests)
Environments, `acceptance/test_m2_environments.py`
| Criterion | Test |
|---|---|
| Logistic values match the closed form (incl. half capacity at t = ln 9 / r) | `test_logistic_noise_free_matches_closed_form` |
| Gompertz values match the closed form | `test_gompertz_noise_free_matches_closed_form` |
| Richards values match the closed form; shape 1 equals logistic | `test_richards_matches_closed_form_and_reduces_to_logistic` |
| Lotka-Volterra matches a high-precision reference and conserves its first integral | `test_lotka_volterra_matches_reference_and_conserves_invariant` |
| Holling II and III match high-precision references | `test_holling_noise_free_matches_reference` |
| Equilibrium starts stay constant | `test_equilibrium_starts_stay_constant` |
| Noise is unbiased in log space with the configured scale | `test_lognormal_noise_is_unbiased_with_configured_scale` |
| Cost counts measurement times; over-budget experiments refused without charge | `test_cost_and_over_budget_refusal` |
| Invalid growth and predator-prey experiments refused without charge | `test_invalid_growth_experiments_refused`, `test_invalid_predator_prey_experiments_refused` |
| Invalid law parameters rejected | `test_invalid_law_parameters_rejected` |
| Same seed reproduces, different seed differs | `test_same_seed_reproduces_and_different_seed_differs` |

Hypotheses, `acceptance/test_m2_hypotheses.py`
| Criterion | Test |
|---|---|
| Libraries hold exactly the agreed candidates, no held-out law | `test_libraries_hold_the_agreed_candidates` |
| No data gives the uniform prior and an abstention | `test_fit_without_data_returns_uniform_prior` |
| Uninformative data (start at capacity) keeps the prior and abstains | `test_uninformative_data_keeps_prior_and_abstains` |
| Equally good fits are separated by exactly the BIC parameter penalty | `test_bic_penalty_separates_equally_good_fits` |
| Noise-free growth data names the law and recovers its parameters | `test_noise_free_growth_data_identifies_law` |
| Noise-free predator-prey data names the law and recovers its parameters | `test_noise_free_predator_prey_data_identifies_law` |
| Fitting is deterministic | `test_fit_is_deterministic` |
| Decision applies the threshold | `test_decide_applies_threshold` |

Selectors, `acceptance/test_m2_selectors.py`
| Criterion | Test |
|---|---|
| Random is seeded and uniform | `test_random_selector_is_seeded_and_uniform` |
| Space-filling is maximin in log-scaled coordinates | `test_space_filling_is_log_scaled_maximin` |
| Query-by-committee picks the largest disagreement | `test_query_by_committee_picks_largest_disagreement` |
| Expected information gain picks the most discriminating experiment | `test_expected_information_gain_picks_most_discriminating` |

Episodes and evaluation, `acceptance/test_m2_evaluation.py`
| Criterion | Test |
|---|---|
| Wilson interval matches reference values | `test_wilson_interval_matches_reference` |
| Student-t interval matches reference values | `test_mean_interval_matches_reference` |
| An episode spends the budget in whole experiments and records valid posteriors | `test_episode_spends_budget_in_whole_experiments` |
| The run record is reproducible, labelled JSON | `test_run_record_is_reproducible_json` |
| Every selector names the true growth law in an easy setting | `test_easy_growth_episode_names_true_law` |
| Expected information gain names the true predator-prey law in an easy setting | `test_easy_predator_prey_episode_names_true_law` |
| The smoke benchmark writes a labelled report with intervals | `test_smoke_benchmark_writes_labelled_report` |

### Testing decisions
Seams (agreed with the owner): the public interfaces of `axiom.envs`, `axiom.hypotheses`, `axiom.select` and `axiom.eval`, plus the benchmark command. Selectors take the candidate pool as an argument so tests can offer informative and uninformative experiments side by side. Expected values come from independent sources computed when the tests were written: closed forms for logistic, Gompertz and Richards; an 8th-order Runge-Kutta integration (rtol 1e-13) cross-checked against an implicit Radau integration for the predator-prey laws; the Lotka-Volterra first integral; hand-derived equilibria; the BIC formula by hand for exact fits; Wilson and Student-t intervals by hand and against SciPy's independent implementations. The "easy setting" episode tests are behavioural: low noise (0.05) and generous budgets where a prototype written while authoring identified the law within two to four experiments. Implementers add unit and property tests in `tests/` (e.g. posterior sums to 1, budget never negative, prefix property of traces).

### Evaluation protocol
- **Configurations.** `full`: both domains; for each development law 10 seeds (0 to 9) and for each held-out law 10 seeds, so 20 development and 10 held-out episodes per (domain, selector); all four selectors. `smoke`: growth domain only, seeds 0 and 1, budgets 3 and 4.5.
- **Settings.** Measurement times 2, 4, 6, 8, 10 (5 measurements, cost 1.5 per experiment); assumed and true noise sigma 0.3; candidate pool 32; expected information gain uses 64 samples per law; threshold 0.95; episode budget 15 (10 experiments). Accuracy is read from trace prefixes at budgets 3, 6, 9 and 15.
- **Seeds.** Each episode seed is split into independent streams (truth parameters, environment noise, candidate pool, selector) with NumPy's seed-sequence spawning, so changing a selector never changes the truth or the noise.
- **Metrics.** Identification rate on development laws; abstention rate on held-out laws; wrong-confident rate (a named law that is not the truth); mean cost until the posterior of the true law first stays at or above the threshold, over identified episodes. Proportions carry Wilson 95% intervals, means Student-t 95% intervals.
- **Reporting.** Every number is labelled synthetic simulation and, for runtimes, measured or estimated. A selector is called better than another only where the intervals do not overlap; otherwise the report says no difference was measured. Negative results are reported, including the expected one that no baseline abstains reliably on held-out laws (the gap Milestone 3 targets).

## Research hypothesis (project level, refined in Milestone 3)
A cost-aware experiment-selection method that accounts for an inadequate hypothesis set recovers laws with fewer measurements than random, space-filling, query-by-committee and expected-information-gain baselines, and abstains correctly when the law is unidentifiable. Evaluation: held-out equation families, at least 10 seeds, 95% confidence intervals.

## Resolved questions
- Further environments for Milestone 2: population growth (logistic vs Gompertz) and predator-prey (Lotka-Volterra vs Holling type II), decided 2026-12-08.
- Time-dependent measurement cost: not in Milestone 2; cost stays flat (1.0 per experiment + 0.1 per measurement). Time-dependent cost is a Milestone 3 ablation, decided 2026-12-08.

## Open questions (Milestone 2, each with a recommendation to confirm)
- **Ranges and bounds.** The fitting bounds and ground-truth ranges in the table are proposals. Recommendation: accept them; the benchmark ticket may widen a truth range if a sampled law leaves [1e-3, 1e7] within the horizon, recording the change.
- **Held-out families.** Richards with shape in [3, 5] and Holling type III. Recommendation: accept; add a Richards range with shape in [0.2, 0.5] (between Gompertz and logistic) in Milestone 3.
- **Noise level of the full benchmark.** A prototype showed that at sigma 0.05 every selector identifies growth laws within a few experiments, so baselines would not separate; at sigma 0.3 with 5 measurements they did. Recommendation: sigma 0.3 for both domains, recalibrated once on seeds outside 0 to 9 if random selection is at ceiling or floor.
- **Prey explosion under Holling II.** Without prey self-limitation, Holling II trajectories can grow by orders of magnitude within the horizon. Recommendation: keep the agreed form for Milestone 2 (the multiplicative noise and log-space fit handle the scale); consider adding prey carrying capacity to both predator-prey laws in Milestone 3.
- **Known noise.** The posterior assumes the experimenter knows the instrument's noise sigma. Recommendation: keep for Milestone 2; a misspecified-sigma ablation belongs with the Milestone 3 robustness study.
- **Measurement-time design.** Selectors choose initial conditions only; the measurement times are fixed per episode. Recommendation: keep; choosing times becomes meaningful with time-dependent cost in Milestone 3.
