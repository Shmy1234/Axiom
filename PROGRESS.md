# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
Milestone 2 implementation, tickets #8 to #15 (issues on GitHub), one branch and PR each, stacked in order.

## Done (verified)
- #8 growth environment: `PopulationGrowth`, validated law types, shared `envs/contract.py` (budget, time validation, lognormal noise). Branch `agent/8-growth-env`, PR #16.
- #9 predator-prey environment: `PredatorPrey`, log-space DOP853 (rtol 1e-11), `predator_prey_trajectory` for reuse by fitting. Branch `agent/9-predator-prey-env` (stacked on #8), PR #17.
- #10 growth hypotheses: `Library`/`Candidate`, bounded log-space least squares with a fixed 3x3 multi-start, BIC posterior, `decide`. Branch `agent/10-growth-hypotheses` (stacked on #9), PR opened.
- #11 predator-prey fitting: batched log-space integration (`envs.log_trajectories`, all starts and experiments in one solve), grid screening then least squares on the best 3 starts with a batched finite-difference Jacobian. Branch `agent/11-predator-prey-fitting` (stacked on #10), PR opened.
- #12 selectors: `Selector` protocol, `RandomSelector`, `SpaceFillingSelector` (log-scaled maximin). Branch `agent/12-selectors-basic` (stacked on #11), PR opened.
- #13 selectors: `QueryByCommittee`, `ExpectedInformationGain` (Monte Carlo mutual information, tested against the prior entropy), `hypotheses.predict_log(s)` (batched per time grid). With an empty committee (no fit yet) both return index 0. Branch `agent/13-selectors-qbc-eig` (stacked on #12), PR opened.
- #14 episode and statistics: `run_episode` (fresh seeded pool per step, whole experiments only, no early stop), byte-reproducible JSON run record (schema 1, label, settings incl. seed, steps, decision), `wilson_interval`, `mean_interval`. Branch `agent/14-episode-eval` (stacked on #13). Easy predator-prey episodes take 7 to 12 s each (measured, laptop).

## In progress
Nothing partial.

## Next (max 5, ordered)
1. #15 benchmark command `python -m axiom.eval {smoke|full} --out DIR` (stack on `agent/14-episode-eval`; `__main__.py` is still a stub; use seed-sequence spawning per episode).
2. Owner: merge the stack in order, fix the logistic acceptance test, activate acceptance tests.

## Decisions made
- Shared contract code lives in `envs/contract.py`; law value types validate in `__post_init__` via `PositiveParameters`.
- Fits: `Candidate.predict` is batched over parameter rows; refit measured 0.5 to 11 s at noise 0.3 with 1 to 3 experiments (local laptop).
- Growth trajectories are closed forms (Richards via a logistic in u = (N/K)^theta).

## Gotchas / do not
- `acceptance/test_m2_environments.py::test_logistic_noise_free_matches_closed_form` passes times `(1.0, 3.0, ln 9)`, which are not increasing, so it cannot pass under FR-2/FR-9. Needs an owner fix to the test (sort the times and values); not edited here.
- Passing acceptance cases show XPASS(strict) (red under `./verify`) until the owner activates them.

## How to verify
`./verify --fast`; `./verify --full`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`
