# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
Milestone 2 spec and pending acceptance tests (competing laws, fitting, posterior, four baseline selectors, seeded evaluation), for owner approval on branch `human/m2-spec`.

## Done (verified)
- Milestone 1 complete: `DampedOscillator` implemented, its acceptance tests active and green.
- `docs/spec.md`: Milestone 2 section (FR-7 to FR-23, public interface, NFRs, success criteria, testing decisions, evaluation protocol); the two Milestone 1 open questions resolved; new open questions carry recommendations.
- `docs/architecture.md`: `hypotheses`, `select`, `eval` packages, dependency direction, episode data flow, invariants.
- Interface stubs (raise `NotImplementedError`) in `src/axiom/envs/populations.py`, `src/axiom/envs/__init__.py`, `src/axiom/hypotheses`, `src/axiom/select`, `src/axiom/eval` so the pending tests type-check.
- Pending acceptance tests (`xfail(strict=True)`, 68 cases): `acceptance/test_m2_environments.py`, `test_m2_hypotheses.py`, `test_m2_selectors.py`, `test_m2_evaluation.py`. With `--runxfail` every case fails only on the stubs (or on missing law validation, as intended).
- Reference values computed at authoring time: closed forms (logistic, Gompertz, Richards), DOP853 rtol 1e-13 cross-checked with Radau (predator-prey), SciPy's own Wilson and t intervals.

## In progress
Spec approved by the owner 2026-12-08; PR open for review with the `protected-change` label.

## Next (max 5, ordered)
1. Owner reviews and merges the spec PR after CI is green.
2. Split Milestone 2 into tickets (`to-tickets`): envs, hypotheses, selectors, episode + run record, benchmark command.
3. Implement tickets test-first; report XPASS(strict) when acceptance tests are ready for activation.
4. Run the full benchmark; report results labelled synthetic simulation with intervals.

## Decisions made
- Environment shape: one class per domain (`PopulationGrowth`, `PredatorPrey`) taking an immutable law value; held-out laws (Richards, Holling III) exist only as ground truth.
- Noise: multiplicative lognormal; fitting by least squares on log values.
- Posterior: BIC with known noise sigma, uniform prior; abstain below 0.95; Holling II handling time bounded below by 0.1 so the library is not nested.
- Selectors rank a pool passed in by the caller and return an index; ties go to the lowest index.
- Episodes never stop early, so trace prefixes give the accuracy-versus-budget curve.

## Gotchas / do not
- At noise sigma 0.05 every selector identifies growth laws within a few experiments; the benchmark needs sigma around 0.3 to separate baselines.
- Holling II prey can grow by orders of magnitude within the horizon; keep values in log space.
- A naive predator-prey refit (one ODE solve per experiment per residual) is slow; batch the integration.

## How to verify
`./verify --fast`; `./verify --full`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`

## Open questions for human
See "Open questions (Milestone 2)" in `docs/spec.md` (ranges, held-out families, benchmark noise, Holling II prey growth, known noise, measurement-time design).
