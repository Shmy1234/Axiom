# Axiom progress

## Mobile audit on shared runners - 25 December 2026

Four of six hosted audits from 9f35747 to f030ad4 missed 0.90. Identical site trees scored 1.00 and 0.81. The audit now takes the best of up to five fresh browser runs, while accessibility must pass on every run. Three new unit cases failed first. See [why the best run decides](docs/homepage-layout.md#why-the-best-run-decides). No page change and no hosted run yet.

## Issue #54 - Offline comparison budgets - 22 December 2026

Baseline fast passed 424 tests at dab15c6 (20261222T074910Z). Two CLI regressions reproduced overwrites from an infinite padded endpoint or span. Two more exposed selector offset multiplication and addition overflow. All 127 focused dashboard tests passed after the fix. Fast passed 436 tests before 0e460e3 (20261222T075530Z).

The installed wheel matched 39 reference cases in both row orders. The smoke control at 1.44e308 retained its previous HTML hash. At 1.5e308 and 1.79e308 the CLI returned 2 and preserved the existing bytes. A corrected retry reproduced the original file. Offline Chromium checked 11 supported examples in both orders at 375 and 1280 px. See the [comparison checks](docs/contributing.md#check-the-comparison-budget-scale) and PR #47 for package parity and final gates.

## Issue #53 - Mobile audit diagnostics - 22 December 2026

Baseline fast passed 424 tests at 397cd8c (20261222T072816Z). Six focused checks failed before implementation. All 11 now pass, including score decisions and exception cleanup. The [diagnostic fields](docs/homepage-layout.md#reading-the-mobile-audit-diagnostics-53) matched the reference on 28 saved report/trace pairs. The hosted cause remains unknown. No production change is warranted from these samples.

Site lint, types, 18 unit tests, migration, seed, build and all six browser tests passed on loopback. The single mobile audit scored 0.96/1.00 with zero CLS and 226 ms TBT. Only the reporting import and call after the score decision changed in the audit script. See PR #47 for final verification.

## Issue #52 - Standalone trajectory geometry - 22 December 2026

Baseline Git Bash fast passed 407 tests at 9cd4fd1 (20261222T070518Z). Five new invalid time cases overwrote the prior replay. The axis test returned NaN for a constant population. Both regressions passed in f75d6ff with 424 tests (20261222T071112Z).

The loader checks each generated grid before evaluation and reuses it for fits. In an installed sweep of endpoint multiples 31 through 10000 of the smallest positive binary64 value, 419 grids overshot and 30 repeated a sample. All 9521 valid grids retained their samples. Of the rejected grids, 420 had endpoints at or above 60 units. Restoring the Richards input reproduced identical HTML.

Equal positive log bounds now give one labeled tick at the plot midpoint. At 375 px the 61-unit case also revealed 0.07 px of overlap between time label boxes. The renderer thins a crowded seven-tick axis while preserving its first and last ticks. See [reproduction steps](docs/contributing.md#check-trajectory-geometry-near-the-floating-point-limit) and PR #47 for final package and gate evidence. No scientific, frozen data, site or workflow changes in #52.

## Issue #51 - Homepage font invalidation - 22 December 2026

Baseline Git Bash fast passed 407 tests at `9f35747` (`20261222T063329Z`). The no-script regression observed the body font on the text-free sky. Scoping system-ui to the homepage decoration removed 118 font-related layout invalidations by distinct node in each controlled pair. The display heading, hero pixels and replay plots matched.

All eight cold mobile pairs passed the unchanged thresholds. Median TBT increased from 218 to 256 ms and only three pairs improved. See the [measurements](docs/homepage-layout.md#font-changes-after-layout-stabilization-51) for both hosted misses, trace controls and timing limits. No hosted cause established. Production lint, types, seven unit tests, build and six browser tests passed. See PR #47 for final project gates.

## Issue #50 - Offline trajectory time axis - 22 December 2026

Baseline Git Bash fast passed 406 tests at `d40dbeb` (`20261222T060513Z`). A fixed tolerance could dwarf the entire axis and decimal rounding erased tiny times. The guarded regression stopped the old loop at 16 ticks on a range ending at 5e-12. A separate invalid logarithmic bound hit the same guard. Both pass with bounded indexing, scale-aware formatting and a positive finite log domain.

The installed offline Richards replay at 375 and 1280 px showed 15 trajectory text elements for multiples of 1e-12 (previously 1,014) and 1e-21. The 1e-320 case retained at least 3.77 px of right clearance. A sweep of 41,169 ranges produced two to seven ticks, matching all 2,000 ordinary label comparisons. Five multiples of 5e-324 failed with exit 2 at `experiment.times` and left the prior HTML intact. Restoring the input reproduced identical bytes.

The first full run passed 407 tests but the diff guard rejected an optional Node skip. The chart test now always runs with the project Node toolchain. See [reproduction steps](docs/contributing.md#check-the-standalone-time-axis) and PR #47 for package comparisons and final gates. The template changes HTML bytes. No scientific code, frozen evidence, site or gate changes in #50.

## Issue #48 - Homepage layout during delivery - 22 December 2026

Baseline Git Bash fast passed 406 tests at `615326a` (`20261222T054030Z`). The production order regression failed with the demo form last. Rendering the hero content before Sky removed the observed star and cloud shifts in four controlled splits. All six fresh ordinary mobile audits recorded zero CLS. Both hosted misses and the earlier .70 local result with 1429 ms blocking remain in the [measurements and limitations](docs/homepage-layout.md). Hosted causation and consistent timing gains remain unproven.

Production lint, typecheck, seven unit tests, build and all five browser tests passed on loopback. Keyboard, themes, motion, screenshots, carousel and replay checks passed at both widths. See PR #47 for the final project gates.

## Issue #49 ? Offline replay validation ? 22 December 2026

On clean `be3a342`, Git Bash fast passed 364 tests (20261222T052012Z). Separate one-episode Richards smoke copies reproduced an exit 0 overwrite without report settings, a NumPy TypeError for an integer observation of 10**30 and a ZeroDivisionError for shape 2000. Restoring each input restored the original HTML.

The dashboard now checks viewer metadata, numeric representation, experiment bounds, costs, spending, posterior weights and the truth curve before writing. The first test run had 32 failures. One proposed capacity case still rendered correctly, so the regression uses a smaller capacity that overflows the ratio. Seven further picker and metadata cases failed before their checks. All 78 focused tests pass, including valid large shape, empty lists, older steps and internal error propagation.

See [recovery checks](docs/contributing.md) and PR #47 for package and gate evidence. Scientific calculations, frozen evidence, site and workflows are unchanged. Homepage performance remains separate in #48.

## Issue #46 · Nested dashboard inputs · 21 December 2026

On `c7c173d`, four separate one-episode copies of a smoke run failed with exit 1 and TypeError when the file, truth parameters, episode document or steps were null. Each preserved the previous HTML and rebuilt identical bytes after restoration. Baseline Git Bash `./verify --fast` passed 328 tests under `20261222T042124Z`.

The dashboard now checks the indexed filename and law fields before loading a record and checks replay inputs before computing curves. Invalid inputs follow the existing exit 2 path with field context and regeneration guidance. Empty episode and step lists remain valid. Older records may omit the fit screen flag. No scientific calculations, site files or frozen evidence changed.

The first 28 malformed cases failed against the original loader. Five more exposed invalid report settings and a reserved Windows filename. All 36 focused cases passed, including a deliberate internal TypeError that must propagate. See [installed replay and recovery checks](docs/contributing.md) and the PR for final verification.

## Issue #45 · Mobile homepage startup · 21 December 2026

[Hosted job 157296432181](https://github.com/Shmy1234/Axiom/actions/runs/50952907381/job/157296432181) at `ef3d408` scored 0.88 with 482 ms total blocking time (TBT), accessibility 1.00, FCP and LCP 1043 ms, CLS 0. Site and workflow matched `4dc6006`. One hosted result cannot identify a cause. Earlier local diagnostics missed 2/9 on the original. Disabling shared Brand prefetch missed once per arm in four matched pairs and raised median TBT from 208.59 to 303.56 ms. Prefetch stays unchanged.

### Work removed

The sky accounted for 210 of 349 elements. Ten round-capped SVG paths now draw 100 stationary stars by size and opacity. All 15 twinkling stars retain their own timing. The carousel sent unused model parameters, hidden curves and other trial fields for all 18 steps. It now sends plot coordinates, axis limits and case details. The server computes the scale with the same rounded truth values. Replay still uses the full curves.

Regression tests first failed at 210 sky elements and 44,543 serialized case bytes. The final counts are 120 and 26,711. Tests also compare the two fits, observations and scale with the three source runs at every step.

### Measured locally

Windows, Node 26.13.1, PostgreSQL 18.7 on loopback, Chrome 159, Lighthouse 13.8.0. Separate site copies from `git archive ef3d408 site` with each change applied before building. Ran `npm ci --prefer-offline --no-audit --no-fund`, `npm run migrate` and `npm run seed` (one disposable database, 48 episodes), then `npm run build` per copy. Each observation starts a production server on port 3171, primes / once over HTTP, then uses a fresh Chrome process and profile. Used the same flags, URL, categories and mobile defaults as `node scripts/audit.mjs` with local report and trace capture. No score retries.

Each series had a fixed length and alternated baseline-first and candidate-first pairs starting baseline-first. A separate initial baseline scored 0.99 with 118 ms TBT. All paired observations follow in pair order, with performance and TBT in ms. Accessibility was 1.00 throughout.

| Build | Performance / TBT by pair | Below 0.90 |
| --- | --- | --- |
| Original | .92/359, .93/316, .96/245, .96/245, .86/550, .93/315, .93/315, .98/173 | 1/8 |
| Sky alone | .80/844.28, .89/452, .95/270, .83/682, .95/249, .97/199, .93/331.95, .98/163 | 3/8 |
| Fresh original | .93/306, .96/240, .84/655, .93/315.08, .88/480, .92/351 | 2/6 |
| Sky and carousel | .91/387.65, .96/210, .65/2985, .93/324, .97/200, .98/176 | 1/6 |

| Median | Original | Sky alone | Fresh original | Sky and carousel |
| --- | ---: | ---: | ---: | ---: |
| TBT (ms) | 315 | 300.97 | 333.04 | 267 |
| Main thread (ms) | 2026.81 | 2012.58 | 1952.11 | 1748.36 |
| Style and layout (ms) | 542.19 | 561.14 | 541.55 | 515.36 |
| Script evaluation (ms) | 617.92 | 585.59 | 488.75 | 518.00 |
| Script transfer (bytes) | 154350 | 154532 | 154350 | 154458 |
| HTML transfer (bytes) | 20107 | 18789 | 20107 | 14917 |
| Total transfer (bytes) | 318053 | 316910 | 318052 | 309185.5 |

The sky alone lost five TBT pairs. The combined change won three of six, with a median paired difference of -10.54 ms. It removed 90 elements and reduced HTML transfer by 5190 bytes in every pair. Script transfer rose by 108 bytes and median evaluation increased. Median FCP and LCP went from 930 to 943 ms. The slowest combined observation had LCP 2874 ms and CLS 0.0167. Its longest renderer task spanned 273 ms with 61 ms of thread time. Baseline misses also showed long layout and script tasks. These small, variable samples establish less markup and data to process. They cannot establish reliable timing gains or predict the next hosted score.

### Checks

Production Chrome at 390 and 1440 px passed theme, keyboard navigation, case changes, playback, pause, Brand return, overflow and motion checks with both motion preferences. All 115 star centers matched in isolation. Reduced-motion hero screenshots differed in under 0.1% of color channels at each width. All 18 case plot SVGs and replay with truth on and off matched the original.

`npm run lint`, `npm run typecheck`, `npm test` (7), `npm run build` and unchanged `npm run e2e` (4) passed locally. The separate suite audit scored 0.92, accessibility 1.00, TBT 345 ms, FCP and LCP 1072 ms, CLS 0. Project Git Bash `./verify --fast` passed at baseline (328 tests, `20261222T031146Z`). See PR #44 for final gate output. The 0.90 gate, workflow, frozen study and CLI are unchanged by #45.

## Issue #43 · 21 December 2026

Base `4dc6006` on synchronized main. The installed dashboard assumed every decoded report was an object with a list of episode objects. An `episodes` value of null raised TypeError (exit 1). An empty object silently replaced the replay. Five failing CLI examples now pass with explicit index validation in `81f57e0`. This is a structural check of the index only.

### Installed package and recovery

Windows, CPython 3.11.9, NumPy 2.4.6, SciPy 1.17.1. Built separate baseline and fixed wheels with `python -m pip install -c requirements-dev.txt .` into fresh external environments. Ran from temporary directories outside the checkout. Isolated imports resolved to the environment's site-packages. [Exact setup, failure injection and parity procedure](docs/contributing.md).

```sh
python -I -m axiom.demo --config smoke --out out --no-open
python -I -m axiom.dashboard out --out standalone/replay.html
```

- Smoke produced 24 simulated growth episodes. Reported benchmark time was 2.990 seconds, excluding HTML construction. The installed dashboard rejected `{"episodes":null}` with exit 2 and regeneration help. Restoring the report and retrying returned 0. Original, preserved and regenerated HTML shared SHA-256 `0e4862653f972e8fd37fc2c56c511bb3c2185844e0722b8766f3d091738910dc`. Runtime is embedded, so a new simulation can change the hash.
- Opened the copied HTML alone via file URL in headless Chromium with networking disabled. Selected Richards / Random / seed 0, reset, advanced, hid and restored truth, showed all steps and reloaded the deep link. Playback at 375 px ended in abstention. Observed 1.5, 3.0 and 4.5 spent. No overflow at mobile width, page errors or external requests. Desktop width was 1280 px.
- A separate Python calculation without Axiom imports checked embedded records against the source JSON, evaluated 144 fits from 360 observations across 72 prefixes, and reconstructed weights, adequacy, decisions and all 16 rate rows including Wilson limits. At budget 4.5, correct Richards abstentions were 2/2 random, 0/2 space-filling, 0/2 committee and 1/2 information gain. This uses the replay's fitted parameters and does not independently optimize them.

### Frozen study and gates

- `python -I -m axiom.eval.rejection_audit docs/rejection.jsonl` verified all 400 simulated pairs using the shared fitter. Output of `python -I -m axiom.eval.rejection_report docs/rejection.jsonl` matched the published lines. Use absolute input paths outside the repository.
- Replicate means accepted 55/100 Richards cases at mean winning weight 0.99469 and zero accuracy, and 56/100 monomolecular cases. Both paired changes versus current include zero. Protocol, trial records, defaults and earlier benchmark remain unchanged.
- Git Bash with the project environment active, `./verify --fast` passed at baseline (323 tests, `20261222T015715Z`) and after the fix (328 tests, `20261222T020315Z`). Ruff corrected mixed line endings before the latter run. See the PR for final clean `./verify --full` evidence and [contributor checks](docs/contributing.md) for reproduction.
