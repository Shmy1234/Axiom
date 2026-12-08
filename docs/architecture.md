# Axiom architecture

Status: initial, Milestone 1.

## Components
- `axiom.envs`: controllable environments. Each owns its hidden ground truth, its noise source (a seeded generator owned by the instance, never global randomness) and its budget ledger. Public surface: the environment class, the experiment and observation value types and two error types.
- Later: `axiom.hypotheses` (candidate laws and fitting), `axiom.select` (experiment-selection policies), `axiom.eval` (benchmark protocol and statistics).

## Dependency direction
`eval -> select -> hypotheses -> envs`. `envs` imports nothing from the other packages. Selection code sees environments only through the public `run` interface, so it cannot read the hidden parameters.

## Invariants
- Budget never goes negative; a refused experiment changes no state (budget and random stream untouched).
- Observations are a pure function of (constructor arguments, sequence of accepted experiments).

## Decisions
See `docs/adr/`.
