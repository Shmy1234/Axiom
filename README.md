# Axiom

**Choose the next experiment, fit competing scientific laws, and see when confidence is misplaced.**

Axiom is a CPU-only scientific discovery workbench. It runs budgeted experiments on seeded simulators, compares four selection strategies, and turns each run into an offline dashboard with observations, posterior trajectories, and decisions against hidden ground truth.

## Try the demo

With the Python environment installed, one command generates the seeded growth benchmark and opens the dashboard:

```sh
python -m axiom.demo
```

Start with **Run replay**, compare methods in **Selectors**, then use **Held-out truth** in **Outcomes**. Those episodes expose the central research problem: a high posterior among candidate laws does not establish that any candidate is correct.

![Dark discovery notebook dashboard replaying a wrong claim on a held-out Richards law with fitted candidate curves, equations, and posterior trajectory](docs/images/dashboard-dark.png)

<details>
<summary>Light theme (1280px) and mobile layout (375px)</summary>

![Warm ivory light theme discovery notebook replaying a Logistic identification with candidate curve fits, equations, and posterior trajectory](docs/images/dashboard-light.png)

![Mobile 375px discovery notebook with single-column layout, trajectory plot, and zero horizontal overflow](docs/images/dashboard-mobile.png)

</details>

The generated `artifacts/demo/dashboard.html` embeds its data, styles, scripts, and charts. Open it directly or share the file; it needs no server, network access, or account. Selected episode, outcome filter, and selector filter roundtrip in the URL fragment. Dark and light themes (WCAG AA contrast), step-by-step replay, arrow-key navigation across filters and outcomes, and a 375px mobile layout are included.

## Why it exists

Different equations can explain the same noisy measurements. Experiments cost money and time, so selecting an informative intervention matters as much as fitting its outcome. Axiom makes that loop inspectable and evaluates both identification and abstention under matched simulated budgets.

Implemented:

- Damped oscillator, population growth, and predator-prey simulation environments with budget accounting and seeded noise.
- Bounded parameter fitting in log space, BIC-based posterior weights, and a posterior-threshold decision.
- Random, space-filling, query-by-committee, and Monte Carlo expected-information-gain selection.
- Held-out equation families, reproducible episode JSON, Wilson rate intervals, and Student-t cost intervals.
- An offline results dashboard showing each experiment, its measurements, the hidden trajectory, and the resulting belief.

This release uses fixed candidate libraries. Symbolic law generation and the proposed cost-aware, structure-robust selector remain research work.

## Quick start

Requires Python 3.11 or newer. NumPy and SciPy are the runtime dependencies. No model service, credentials, or GPU is needed. A [devcontainer](.devcontainer/devcontainer.json) is also provided.

macOS / Linux:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
python -m axiom.demo
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m pip install --no-deps -e .
.venv/Scripts/python -m axiom.demo
```

For a headless machine, use `python -m axiom.demo --no-open` and open the printed HTML path on your own computer. The command prints a progress message while fitting; if the browser does not launch, open that file manually.

Other entry points, using the installed environment's Python:

```sh
python -m axiom.demo --config smoke --out artifacts/smoke
python -m axiom.demo --config demo_predator_prey --out artifacts/predator-prey
python -m axiom.eval smoke --out artifacts/smoke
python -m axiom.dashboard artifacts/smoke --out artifacts/smoke/dashboard.html
```

Predator-prey fitting is more expensive than growth fitting. The `full` benchmark covers both domains and additional seeds and budgets; its runtime and resource targets remain unverified. Use separate output directories to retain different runs.

## Architecture

```mermaid
flowchart LR
    Demo[Demo command] --> Eval[Episode and benchmark runner]
    Eval --> Select[Experiment selectors]
    Select --> Fit[Hypothesis fitting and posterior]
    Fit --> Envs[Seeded environments and law types]
    Eval --> Envs
    Eval --> JSON[Report and episode JSON]
    JSON --> View[Dashboard builder]
    View --> HTML[Self-contained HTML replay]
```

The core dependency direction is `eval -> select -> hypotheses -> envs`. Selectors receive candidate experiments and beliefs; they cannot inspect an environment's hidden law. Independent seed streams control truth parameters, measurement noise, candidate pools, and selection. The dashboard sees ground truth only for evaluation and replay.

Episodes spend their budget in whole experiments and refit after every observation. A trace prefix supplies the result at a smaller budget. Episode records are deterministic for equal inputs; report runtime is a separate measured field and naturally varies.

See the [specification](docs/spec.md), [architecture](docs/architecture.md), and [engineering standards](docs/engineering/index.md).

## Results: synthetic simulation

The following values come from `artifacts/demo/report.json`, produced by `python -m axiom.demo --no-open` in this repository (growth demo run time 6.2 s, measured on Windows). The JSON contains the counts and unrounded intervals.

Simulated configuration: growth domain; seeds 0 through 3; budget 9 cost units; log-noise standard deviation 0.3; decision threshold 0.95. Each selector has 8 development episodes and 4 held-out episodes. All counts, rates, budgets, and intervals below describe synthetic simulation.

| Selector | Development laws identified (simulated) | Identification 95% Wilson interval (simulated) | Held-out abstentions (simulated) | Abstention 95% Wilson interval (simulated) |
|---|---:|---:|---:|---:|
| Random | 5/8 (62.5%) | 30.6% to 86.3% | 0/4 (0%) | 0.0% to 49.0% |
| Space-filling | 4/8 (50.0%) | 21.5% to 78.5% | 0/4 (0%) | 0.0% to 49.0% |
| Query by committee | 4/8 (50.0%) | 21.5% to 78.5% | 0/4 (0%) | 0.0% to 49.0% |
| Expected information gain | 5/8 (62.5%) | 30.6% to 86.3% | 0/4 (0%) | 0.0% to 49.0% |

The identification intervals overlap; these runs establish no difference between selectors. Every selector confidently claimed a candidate on all of its held-out episodes. The baseline posterior can therefore be confident under structural misspecification. Reliable abstention when the candidate library is wrong remains an unsolved part of this project.

The predator-prey demo (`python -m axiom.demo --config demo_predator_prey`, seed 0 only, budget 9, run time 248 s measured on a laptop) is a single seed: each selector identified 2/2 development laws and abstained on 0/1 held-out laws (synthetic simulation). One seed supports inspecting a replay, not comparing selectors.

## Verification

```sh
./verify --fast
./verify --full
```

In Windows PowerShell, use `bash ./verify --fast` with Git Bash installed. Verification checks formatting, lint, types, documentation, hygiene, and tests. The full mode also checks branch/protected-path policy and writes evidence under `artifacts/verify/`.

Automated dashboard regression checks need Node.js but no npm packages:

```sh
node scripts/check-dashboard.mjs
node scripts/check-dashboard.mjs --browser
node scripts/check-dashboard.mjs --serve
```

The default command verifies HTML structure, embedded JavaScript syntax, dark/light WCAG AA contrast ratios, replay/step controls, outcome and selector filters, URL-fragment roundtrip, theme toggle, empty/error states, and accessibility semantics in Node. Adding `--browser` runs the full `tests/dashboard-checks.html` suite in headless Chrome (including 375px and 1280px overflow checks), and `--serve` opens a loopback URL for manual inspection. Fixtures are hand-authored test data, not scientific results. This harness is separate from `verify`; it does not replace a full manual screen-reader audit.

Session verification details and remaining work are in [PROGRESS.md](PROGRESS.md).

## Limitations

- Synthetic systems only; no physical experiments or general scientific-discovery claim.
- Candidate laws use fixed fitting bounds and known observation-noise scale. Posterior confidence is conditional on that library and those assumptions.
- Baseline costs are flat per experiment and measurement time. Selectors choose initial conditions; measurement times stay fixed.
- Small demo samples support inspection, not a superiority claim. The full benchmark has not been run.
- The dashboard is a static replay of generated outputs; it does not run simulations in the browser. Automated Node and headless Chrome checks verify layout, WCAG AA contrast tokens, keyboard navigation, and ARIA attributes, while manual screen-reader testing remains outside automated CI.
