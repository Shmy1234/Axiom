# PROGRESS

## Current goal
Ship the `design/v5` desert field notebook redesign of the generated dashboard (`src/axiom/dashboard/template.html`): one fixed cream and rust palette, no theme switching, two-page replay spread with the experiment log and budget in the right margin.

## Works (verified this session)
- Round 4 (2026-12-12): offline end-user package. `python scripts/package_release.py` builds `artifacts/release/axiom-0.0.0-py311-win-amd64.zip` (axiom, numpy 2.4.6 and scipy 1.17.1 wheels; `notebook/demo.html` and `notebook/residual-comparison.html` with their reports; LICENSE Apache-2.0; README; INSTALL.md from `docs/release-install.md`). Clean unpack verified in a fresh folder outside the repo: `pip install --no-index --find-links wheels axiom` succeeded offline, `axiom.demo --config smoke` wrote a dashboard, invalid `--config` exited 2. README gains the residual comparison table (negative result preserved, no tuning). Screenshots in `docs/images/` recaptured with headless Chrome at 1440x900 and 390x844@2x from the rebuilt demo notebook. Full benchmark not run: estimated over 40 min CPU (predator-prey alone measured 248 s per seed, 10 seeds, 4 selectors) on a shared laptop. Package wheels cover CPython 3.11 on Windows x64 only.
- Round 3 (2026-12-12): opt-in `ResidualSelector` (`src/axiom/select/residual.py`, `docs/fit-screen.md`) with per-experiment residuals on `Belief`; tests cover misfit targeting, noise-level fallback to QBC, empty-history recovery, misaligned residuals, empty pools, unknown selector names (now raise instead of silently using EIG) and opt-in config pairing. `python -m axiom.demo --config demo_residual` (26.6 s measured, same seeds/streams as `demo`): residual matched QBC on every row; the rule fired in 1/12 episodes; held-out abstention 1/4 at budget 9 for residual, QBC and EIG (simulated). Notebook now lists only selectors present in the run. Negative result: no benefit at 0.3 log-noise. Next gap: pooled misfit across experiments or lower-noise configs; screenshots not recaptured.
- Round 2 (2026-12-12): reran `python -m axiom.demo --no-open` after the fit screen (28.7 s measured). Budget 9, simulated: development identified unchanged (EIG/random 5/8, space-filling/QBC 4/8); held-out Richards abstentions rose from 0/4 to 1/4 for EIG, space-filling and QBC, random stays 0/4. No development episode was wrongly abstained relative to before. README metrics updated. `node scripts/check-dashboard.mjs --browser` 8/8 (13 headless Chrome checks). Clean packaging: wheel built, installed into a fresh venv outside the repo, `axiom.demo --config smoke` wrote a dashboard, invalid `--config` rejected by argparse; wheel contains `py.typed` and `dashboard/template.html`. Next gap: most Richards curves pass the screen at 0.3 log-noise, so held-out abstention needs a misfit-seeking selector or a larger budget; screenshots not recaptured.
- Fit screen (2026-12-12, `docs/fit-screen.md`): `fit` marks a belief inadequate when the best candidate's RSS over noise variance exceeds the 99% chi-square quantile at the observation count; `decide`, budget-slice decisions and identification cost all require it. Steps record `adequate` in run JSON; the Web decision panel shows the screen at resolution. Tests in `tests/test_fit_screen.py` cover a confident wrong claim on an omitted Richards law (now abstains), a supported logistic control, defaults and serialized evidence. Upstream audit (PySR, SRBench, BoTorch) recorded with adopt/defer decisions; no code or dependencies imported. Next gate: rerun `python -m axiom.eval demo`, refresh README metrics and screenshots, then `verify --full`.
- design/v5: `./verify --fast` passes and `node scripts/check-dashboard.mjs --browser` passes 8/8; screenshots in `docs/images/` recaptured at 1440x900 and 390x844 with Playwright, 0 horizontal overflow and 0 page errors.
- `src/axiom/dashboard/template.html`: added the `Reset` replay control, staged playback choreography (decision stays `Pending` / `Awaiting final step` until the final step; posterior chart shows only recorded points through the active step; newest observation dots fade over 220 ms during playback while manual stepping and the final step settle immediately), automatic pause on `visibilitychange` and offscreen `IntersectionObserver`, and `prefers-reduced-motion: reduce` fallback (disables Play, surfaces step-control note, removes CSS transitions/animations).
- `docs/design/motion.md`: documented the replay choreography sheet (Context, Transformation, Resolution beats, data provenance, interruption rules, reduced-motion fallback, and rejected animations).
- `docs/video-notes.md`: recorded the one-command demo (`python -m axiom.demo`), 1440 px walkthrough click path, labeled metrics verified against `artifacts/demo/report.json` and `README.md`, and the core design highlight.
- Reproduced `python -m axiom.eval demo` and confirmed exact match of `rows`, `identification_cost`, `settings`, and `episodes` against `artifacts/demo/report.json` and `README.md`.
- Refreshed `docs/images/dashboard-dark.png`, `docs/images/dashboard-light.png`, and `docs/images/dashboard-mobile.png` from `artifacts/demo/dashboard.html`.
- `node scripts/check-dashboard.mjs --browser`: 8/8 checks pass (including 13 headless Chrome browser checks in `tests/dashboard-checks.html`).
- Playwright (Chrome) + axe-core (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`) audit on `artifacts/demo/dashboard.html`: 0 axe violations, 0 console/page errors, and 0 horizontal overflow across 1440 px dark/light, 375 px dark/light, 320 px dark, 200% zoom, held-out replay, and reduced-motion views; verified Reset, manual stepping, playback observation highlight, and offscreen IntersectionObserver pause.
- Full verification (`GUARD_BASE=origin/main bash ./verify --full`): format, lint, types, docs, hygiene, 284 pytest tests, guard diff, and guard commits.

## Unverified
- The `full` benchmark configuration has not been run (long compute).
- Manual screen-reader walkthrough (NVDA/VoiceOver) remains outside automated browser and axe checks.

## Known issues
- Synthetic simulation result to preserve honestly: every baseline selector claimed a candidate law on all held-out growth demo episodes at budget 9 (0/4 abstentions); structure-robust abstention remains Milestone 3 research work.

## Next
1. Merge `agent/v4-polish` once GitHub CI is green.
2. Run the full benchmark and report intervals.
3. Milestone 3: cost-aware, structure-robust selector.

## How to verify
`./verify --fast`; `GUARD_BASE=origin/main ./verify --full`; `node scripts/check-dashboard.mjs --browser`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`
