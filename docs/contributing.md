# Contributing to Axiom

## Development setup

Use Python 3.11 in a fresh environment at the repository root. Run `python -m venv .venv`, then activate with `. .venv/bin/activate` on Unix or `source .venv/Scripts/activate` in Git Bash on Windows.

```sh
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
python -m pytest tests/test_dashboard.py tests/test_dashboard_inputs.py -q
./verify --fast
./verify --full
node scripts/check-dashboard.mjs --browser
```

Fast checks formatting, lint, strict types, documentation, hygiene and tests. Run it before each commit. Run full from a clean branch before pushing. It also checks changes and commits against main and records the environment and JUnit output under `artifacts/verify/`. The separate Node and Chrome suite exercises a fixture. Check the actual installed HTML as well.

Read [project rules](../AGENTS.md), [engineering standards](engineering/index.md), [environment](environment.md), [specification](spec.md) and [architecture](architecture.md) before changing behavior.

## Check a packaged build

Use a new directory outside this checkout for each run. From the root in Bash, with Python 3.11 available, build and install a non-editable copy.

```sh
repo="$PWD"
work=$(mktemp -d)
python -m venv "$work/venv"
cd "$work"
py=venv/bin/python
if [ -f venv/Scripts/python.exe ]; then py=venv/Scripts/python.exe; fi
"$py" -m pip install -c "$repo/requirements-dev.txt" "$repo"
"$py" -I -c "import axiom; print(axiom.__file__)"
"$py" -I -m axiom.demo --config smoke --out out --no-open
mkdir standalone
cp out/dashboard.html standalone/replay.html
```

Confirm the printed path is under the temporary environment. Disconnect networking and open `standalone/replay.html` directly. Select Richards, Random and seed 0. Reset should show 1.5 spent. Next step should show 3.0. Toggle hidden truth and check the curve changes. All steps should show 4.5 spent. Reload the URL and check Richards remains selected. At 375 px width, reset and play through the final abstention. Only the HTML file should load.

## Fail and recover

In the disposable directory above, replace the report temporarily with valid JSON of the wrong shape. Run each command separately. The dashboard command should exit 2, suggest regeneration and leave the HTML byte-for-byte intact.

```sh
cp out/report.json original.json
printf '%s\n' '{"episodes":null}' > out/report.json
"$py" -I -m axiom.dashboard out --out standalone/replay.html
cmp out/dashboard.html standalone/replay.html
cp original.json out/report.json
"$py" -I -m axiom.dashboard out --out standalone/replay.html
cmp out/dashboard.html standalone/replay.html
```

If the original report is lost, rerun the demo into a fresh directory. To test a nested failure, back up the first file listed in `out/report.json` under `out/episodes/`. Set its `steps` to `null`, then repeat the dashboard and comparison commands. Expect exit 2 with the filename and `steps`. Restore the episode and repeat both commands for a successful rebuild. An empty list means no recorded experiments and remains valid.

To reproduce issue #49, use a separate copy of the smoke run for each change. Delete `settings` from the report, set the first observed value in `growth-random-richards-0.json` to the integer `1000000000000000000000000000000`, or set the matching report entry's `truth_parameters.shape` to `2000`. For each case, check exit 2, the affected field, regeneration guidance and unchanged output. Restore the original file and check exit 0 and identical bytes.

The viewer uses report labels, settings (including episode budget, threshold and noise), runtime, comparison rows and episode picker fields. Older runs can omit the selector list, identification costs and the step's fit screen flag. Keep the rest of the report intact when testing an empty episode list.

The loader checks measurement times, initial populations and costs against the environment contract. It checks cumulative spending, probability ranges and normalized posteriors. Integer inputs used in calculations must be safe in the browser's binary64 representation. Curve inputs must support the time grid and log plot scale. The Richards check depends on the initial population, capacity and shape together. A shape of 2000 can work when the initial population equals capacity. Error paths use zero-based indexes. These checks cannot establish that a record is authentic or that the scientific claims are correct.

## Check the standalone time axis

Run `node tests/dashboard-axes.cjs` or the focused `pytest tests/test_dashboard_axes.py` check with the development environment's Node runtime. The test caps array growth and execution time before probing extreme scales.

Use a disposable one-episode Richards smoke run. In every step set the five times to multiples of 1e-12, then rebuild. Open the new HTML offline at 375 and 1280 px. Expect six time labels from 0 through 5e-12 with no clipping or overlap. Repeat with 1e-21 and 1e-320 only after the bounded test passes. Five multiples of 5e-324 cannot resolve the curve grid. Expect exit 2 naming `experiment.times` and unchanged output. Restore the last working input and compare the rebuilt bytes. Across template versions compare embedded `axiom-data` separately because the HTML includes the chart code.

### Check trajectory geometry near the floating-point limit

Use a disposable copy of the same Richards episode. Set `u = math.ulp(0.0)` in Python. Replace the times in every step with `[u, 2*u, 3*u, 4*u, k*u]`. For k of 31, 59, 91, 1710 and 1711, expect exit 2 naming the episode and `steps[0].experiment.times`, regeneration guidance and an intact previous replay. Restore the input and compare the rebuilt bytes.

For k of 60, 61 and 1712, inspect the embedded truth and fitted curves. Each must retain the original 60 samples from `numpy.linspace(end / 60, end, 60)`. Check that the samples are finite, start above zero and increase strictly to the endpoint. At both widths show all steps and inspect each trajectory path. With the same endpoint in every step, the x coordinates should advance to the right plot boundary and stay inside it. In a mixed range, distinct times can share a screen pixel.

For the population axis use a one-step Logistic episode with rate 60000, capacity u, initial population 5, time 1 and an observation equal to capacity. Set cost and spent to 1.1, library to `["legacy"]` and posterior to `{"legacy": 1}`. Repeat with capacity and observation both 2u, then 3u. The first two cases should show one population tick labeled `5e-324` and `1e-323` respectively. Check that the truth path and observation share the plot midpoint and that no SVG attribute contains NaN or Infinity. The 3u control retains its ordinary log projection.

## Check the comparison budget scale

Use the disposable smoke copy above. Change only the last entry in `report.json` under `rows`, setting its `budget` to `1.79e308`. Run the dashboard command against the existing HTML. Expect exit 2 with the row index, `.budget` and recovery guidance. Check the original bytes with `cmp`. Repeat with `1.5e308`. The first value overflows the upper bound after 12% padding. The second gives finite bounds whose difference overflows. Restore the report and confirm the rebuilt HTML matches.

Try `1.44e308` in the same position and reverse the row order. Open each successful build offline at 375 and 1280 px. Check the first and last budget ticks in each comparison SVG have distinct x coordinates and no geometry contains NaN or Infinity. Intermediate budgets may share a pixel. A single budget at the maximum finite float has equal padded bounds and uses the center of the frame.

All domains share the sorted distinct budgets and the viewer's selector order. The minimum gap scales the selector offsets. With only 0 and `1.44e308` and four selectors, multiplying the gap by 1.5 overflows before the 0.06 factor applies. With `1.685e308` and `1.785e308` and all six selectors, adding the robust offset at the upper budget overflows. Removing just that point keeps the other points valid. Keep these checks in sync with `rateChart` and `frame` when changing the viewer.

## Check the simulated values

Read each episode JSON in report order and compare its steps to the embedded `axiom-data` JSON. For each prefix, use the fitted rate r and capacity K from that step and each experiment's own initial population N. At each measurement time t set u = exp(-rt). Logistic predicts K / (1 + (K/N - 1)u) and Gompertz predicts K(N/K)^u.

Sum squared log ratios of observation to prediction for each candidate. Both laws have two parameters so their BIC penalties cancel. Logistic weight is the sigmoid of (Gompertz RSS - logistic RSS) / 0.18. Require a winning weight of at least 0.95 and chi-square upper-tail probability at least 0.01 for the smaller RSS divided by 0.09, using the observation count as degrees of freedom.

At budgets 3 and 4.5, score the last affordable whole experiment. Count abstention as correct only on Richards. Compare counts and rates by selector and truth category, then check intervals using SciPy's `binomtest(...).proportion_ci(method="wilson")`. This checks scoring conditional on the fitted parameters. It cannot certify optimizer convergence.

For the independent fixed-design study, follow the [rejection audit and reproduction instructions](rejection.md). Keep the [frozen protocol](rejection-protocol.md) and recorded trials intact.

## Other entry points

Run these from the checkout with the development environment active.

```sh
python -m axiom.demo --no-open
python -m axiom.demo --config demo_predator_prey --out artifacts/predator-prey
python -m axiom.eval smoke --out artifacts/smoke
python -m axiom.dashboard artifacts/smoke --out artifacts/smoke/dashboard.html
```

The optional [Next.js companion site](../site/) reads precomputed runs from `site/data/runs/`. Its database, accounts and optional services are separate from the standalone HTML. See the [home](images/site-home.png), [dashboard](images/site-dashboard.png) and [replay](images/site-replay.png) captures.

```sh
cd site
npm ci
cp .env.example .env.local
```

Set `DATABASE_URL`, `BETTER_AUTH_SECRET` and `BETTER_AUTH_URL` for a local development database and server. The copilot, OAuth, email and Turnstile use optional keys listed in the example. Run `npm run migrate && npm run seed` on that development database, then `npm run dev`. Site checks are `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` and `npm run e2e`.
