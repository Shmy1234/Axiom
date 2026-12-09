# Axiom architecture

Status: Milestone 2 (approved with the Milestone 2 spec, 2026-12-08; Milestone 1 parts unchanged).

## Components
- `axiom.envs`: controllable environments and the law value types. Each environment owns its hidden law, its noise source (a seeded generator owned by the instance, never global randomness) and its budget ledger. Public surface: `DampedOscillator`, `PopulationGrowth`, `PredatorPrey`, the six law types, the experiment and observation value types and the two error types. Laws are plain immutable values with validated parameters; an environment keeps its law private.
- `axiom.hypotheses`: candidate law libraries per domain, least-squares fitting in log space, the BIC posterior over laws and the threshold decision. Public surface: `growth_library`, `predator_prey_library`, `Library`, `fit`, `Belief`, `decide`. It predicts a candidate law's trajectory for an experiment; it never touches an environment.
- `axiom.select`: the `Selector` protocol and the four baselines (`RandomSelector`, `SpaceFillingSelector`, `QueryByCommittee`, `ExpectedInformationGain`). A selector ranks a candidate pool given a `Belief` and the experiments already run, and returns an index.
- `axiom.eval`: the episode loop (`run_episode`, `EpisodeSettings`, `Episode`, `Step`), JSON run records, interval statistics and the benchmark command (`python -m axiom.eval`). It is the only package that holds an environment and a selector together.

## Dependency direction
`eval -> select -> hypotheses -> envs`. Each package imports only packages to its right; `envs` imports none of them. Selection and hypothesis code see an environment only through `run` results passed to them by `eval`, so they cannot read hidden laws or parameters. Law types live in `envs` because environments are constructed from them; `hypotheses` reuses them to express fitted laws.

```
eval ──> select ──> hypotheses ──> envs
  └──────────────────────────────────^   (eval constructs environments and runs experiments)
```

## Data flow of one episode
1. `eval` draws a candidate pool from its seeded generator (initial populations log-uniform over the legal ranges, fixed measurement times).
2. The selector returns an index into the pool, using the current `Belief`.
3. `eval` runs the chosen experiment on the environment (budget charged, noise drawn).
4. `hypotheses.fit` refits every candidate law on all data so far and returns a new `Belief`.
5. The step (experiment, observation, cost spent, posterior) is appended to the run record; the loop ends when the budget cannot pay for another experiment, then `decide` names a law or abstains.

## Invariants
- Budget never goes negative; a refused experiment changes no state (budget and random stream untouched).
- Observations are a pure function of (constructor arguments, sequence of accepted experiments).
- Fitting is a pure function of (library, data, assumed noise); the posterior sums to 1.
- A selector's choice is a pure function of (its seed, the sequence of calls it received).
- An episode's run record is a pure function of (environment arguments, selector arguments, settings, episode seed); a trace prefix equals the run with the smaller budget.
- Held-out laws never appear in a library.

## Decisions
See `docs/adr/` and the Milestone 2 section of `docs/spec.md` (posterior, noise model, non-nested library).
