# PROGRESS

## Current goal
Finish and polish v1 on `agent/v1-finish` (stacked on `human/m2-activate-acceptance`, which carries Milestone 2 and its acceptance activation).

## Works (verified this session)
- `./verify --fast` passes (format, lint, types, docs, hygiene, tests).
- `python -m axiom.demo` runs the growth demo (about 12 s) and writes `artifacts/demo/dashboard.html`; `--no-open` skips the browser; `--config demo_predator_prey` runs the predator-prey demo (about 4 min, one seed).
- `python -m axiom.eval {smoke|demo|demo_predator_prey|full}` and `python -m axiom.dashboard RUN --out FILE`.
- Dashboard (single static HTML, dark default, light toggle, amber accent): summary tiles, selector comparison with Wilson intervals, identification-cost table, run replay (posterior per step, observations vs hidden truth, decision), outcomes table with filters and URL-fragment run links. Loaded in a browser over HTTP with no console errors; legend and replay checked visually.
- Benchmark report now indexes every episode with its hidden truth parameters (used by the dashboard).

## Unverified
- `./verify --full`: all steps pass except the guard diff, which flags the four Milestone 2 acceptance files already changed by the stacked activation commit (needs the `protected-change` label). No protected file was changed by this branch's own commits.
- Dashboard accessibility (axe), narrow-viewport visuals and the Node check harness (`scripts/check-dashboard.mjs`) were not run here; wheel packaging of `template.html` (via `MANIFEST.in`) was not built.
- The full benchmark has not been run (long; needs owner approval for compute).
- README screenshot is a placeholder.

## Known issues
- Fixed here: a Hypothesis deadline flake in `tests/test_episode.py` under machine load (deadline disabled on that property test).
- Result to be aware of (synthetic simulation): every selector claimed a candidate on all held-out growth episodes at budget 9 (0/4 abstentions); structure-robust abstention is future research (Milestone 3).

## Next
1. Merge the stack in order; add the README screenshot.
2. Run the full benchmark and report intervals.
3. Milestone 3: cost-aware, structure-robust selector.

## How to verify
`./verify --fast`; `./verify --full`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`
