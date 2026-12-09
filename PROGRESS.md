# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
Milestone 2 implementation, tickets #8 to #15 (issues on GitHub), one branch and PR each, stacked in order.

## Done (verified)
- #8 growth environment: `PopulationGrowth`, validated law types, shared `envs/contract.py` (budget, time validation, lognormal noise). Branch `agent/8-growth-env`.
- #9 predator-prey environment: `PredatorPrey`, log-space DOP853 (rtol 1e-11), `predator_prey_trajectory` for reuse by fitting. Branch `agent/9-predator-prey-env` (stacked on #8).

## In progress
Nothing partial.

## Next (max 5, ordered)
1. #10 growth hypotheses (stack on `agent/9-predator-prey-env`).
2. #11 predator-prey fitting, #12 and #13 selectors, #14 episode and stats, #15 benchmark command.

## Decisions made
- Shared contract code lives in `envs/contract.py`; law value types validate in `__post_init__` via `PositiveParameters`.
- Growth trajectories are closed forms (Richards via a logistic in u = (N/K)^theta).

## Gotchas / do not
- `acceptance/test_m2_environments.py::test_logistic_noise_free_matches_closed_form` passes times `(1.0, 3.0, ln 9)`, which are not increasing, so it cannot pass under FR-2/FR-9. Needs an owner fix to the test (sort the times and values); not edited here.
- Passing acceptance cases show XPASS(strict) (red under `./verify`) until the owner activates them.

## How to verify
`./verify --fast`; `./verify --full`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`
