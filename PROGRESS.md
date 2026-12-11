# PROGRESS

## Current goal
Redesign the offline Axiom dashboard on `agent/v3-design` as a replay-first discovery notebook with per-step candidate curve fits, dark and warm ivory light themes, accessibility verification, and refreshed README screenshots.

## Works (verified this session)
- `src/axiom/dashboard/data.py`: reconstructs per-step fitted candidate curves, fitted parameters, and log RSS from observations through each step using `fit_candidate`, while preserving recorded posterior weights and final decisions; covered by unit tests in `tests/test_dashboard.py`.
- `src/axiom/dashboard/template.html`: replay-first discovery notebook layout with dark theme and warm ivory (`#F6F4EF`) light theme honoring initial `prefers-color-scheme`, ultramarine/rust/teal series palette, serif headings and accessible differential equations, step transport with play/pause and hidden-truth toggle, held-out misspecification caveat, collapsible observation/rate data tables, and reduced-motion support.
- `node scripts/check-dashboard.mjs --browser`: 8/8 checks pass (HTML/JS offline invariants, dark/light WCAG AA contrast tokens, VM replay/filters/theme/error states, accessibility semantics, and 12 headless Chrome checks in `tests/dashboard-checks.html`).
- Playwright (Chrome) + axe-core (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`) verification on `artifacts/demo/dashboard.html` at 1440px and 375px in dark and light themes plus held-out replay with `prefers-reduced-motion: reduce`: 0 axe violations, 0 console errors, 0 horizontal overflow, non-overlapping log-scale Y-axis ticks, and verified keyboard navigation (skip link, focus handoff, arrow keys, hidden-truth toggle, step controls).
- Refreshed `docs/images/dashboard-dark.png`, `docs/images/dashboard-light.png`, and `docs/images/dashboard-mobile.png` from the redesigned dashboard and updated `README.md` image alt text.
- Full verification (`./verify --full`): format, lint, types, docs, hygiene, 284 pytest tests, guard diff, and guard commits.

## Unverified
- The `full` benchmark configuration has not been run (long compute).
- Manual screen-reader walkthrough (NVDA/VoiceOver) remains outside automated browser and axe checks.

## Known issues
- Synthetic simulation result to preserve honestly: every baseline selector claimed a candidate law on all held-out growth demo episodes at budget 9 (0/4 abstentions); structure-robust abstention remains Milestone 3 research work.

## Next
1. Merge `agent/v3-design` once GitHub CI is green.
2. Run the full benchmark and report intervals.
3. Milestone 3: cost-aware, structure-robust selector.

## How to verify
`./verify --fast`; `./verify --full`; `node scripts/check-dashboard.mjs --browser`; `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`
