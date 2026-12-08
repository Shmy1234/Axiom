# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
Issue #2: implement `DampedOscillator` (Milestone 1, FR-1 to FR-6).

## Done (verified)
- `DampedOscillator` implemented in `src/axiom/envs/__init__.py` (closed-form trajectory, all damping regimes; seeded instance Generator).
- Unit and property tests in `tests/test_damped_oscillator.py` (30 pass).
- `pytest --runxfail acceptance/`: all pass (14 incl. parametrized cases). Under plain verify they show XPASS(strict): ready for activation.

## In progress
Nothing. Awaiting review/PR and human activation of the acceptance tests.

## Next (max 5, ordered)
1. Human activates acceptance tests (removes `pytestmark`, protected change).
2. Milestone 2 tickets (more environments, baseline selectors).

## Decisions made
- Overdamped branch uses exp(r1 t)*(x0+(v0-r1 x0) g), g via expm1: the cosh/sinh form gave NaN for k=1, c=100, t=20 (review finding, fixed with regression + energy-bound property tests).
- Closed form instead of an ODE solver: exact to float rounding, no step control.
- Invalid experiment is reported before budget errors; budget check has 1e-9 float slack.
- Constructor arguments are validated (ValueError).

## Gotchas / do not
- Randomness is drawn only after validation and the budget check, so refused experiments leave the noise stream untouched.

## How to verify
`./verify --fast`; `./verify --full`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`

## Open questions for human
- Should measurement cost depend on time (spec open question)?
