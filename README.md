# Axiom

> **Budget-constrained scientific discovery workbench that selects informative experiments, fits competing differential equations, and exposes overconfidence under structural misspecification.**

`Python 3.11` · `NumPy / SciPy` · `Self-Contained HTML Replay` · `pytest` · `14 browser checks (measured)` · `CPU-Only · Zero API Keys`

![Axiom field notebook replaying a held-out Richards law episode, with the trajectory plot on the left and the experiment log and budget in the right margin](docs/images/dashboard-dark.png)

## Simulated rejection study

Across **400 fresh simulated trials**, the replicate-mean screen still selected a wrong law on **55/100 Richards** and **56/100 monomolecular** trials. The existing screen made 58 and 67 such selections. Both paired 95% intervals for the change include zero. The default remains unchanged.

[Protocol and seed manifest](docs/rejection-protocol.md) | [Results and reliability curves](docs/rejection-results.md) | [Interpretation and reproduction](docs/rejection.md)

## In short

*Automated experiment selection.* I built Axiom, a research simulation tool that automatically chooses which measurements to take when experiments are limited. It compares competing scientific models and checks whether they adequately explain the data. I evaluated it across two hundred forty simulated runs. In a small missing-model test, one selection method correctly declined to choose an incorrect model in seven out of ten cases.

**Walkthrough video:** [watch the two-minute demo](docs/media/walkthrough.mp4). It walks through the real app, the key code and the measured results, with music, sound effects and burned-in captions. An [SRT copy](docs/media/walkthrough.srt) and the [image credits](docs/media/walkthrough-credits.md) are alongside.

## Headline Performance & Verification Results

Full simulated benchmark, 240 episodes: query by committee correctly abstained on **7/10** held-out Richards episodes, expected information gain identified **15/20** growth development episodes, and all four selectors identified **80/80** predator-prey development episodes. Details are in [Full benchmark](#full-benchmark-measured).

The default growth results in this table are **simulated** from `artifacts/demo/report.json` (`python -m axiom.demo --no-open`, growth domain, seeds 0–3, budget 9 cost units, log-noise SD 0.3, posterior threshold 0.95; 8 development and 4 held-out episodes per selector). Runtime and test counts are **measured**.

| Metric | Result | Provenance | Source / Command |
|---|---:|---|---|
| Growth benchmark runtime (Windows, CPU-only) | **28.7 s** | `measured` | `python -m axiom.demo --no-open` (`artifacts/demo/report.json`) |
| Predator-prey single-seed demo runtime (seed 0) | **248 s** | `measured` | `python -m axiom.demo --config demo_predator_prey` |
| Development laws identified (EIG & Random) | **5/8 (62.5%)** *(95% Wilson: 30.6%–86.3%)* | `simulated` | `artifacts/demo/report.json` |
| Development laws identified (Space-filling & QBC) | **4/8 (50.0%)** *(95% Wilson: 21.5%–78.5%)* | `simulated` | `artifacts/demo/report.json` |
| Held-out Richards abstentions (EIG, space-filling, QBC; random 0/4) | **1/4 (25.0%)** *(95% Wilson: 4.6%–69.9%)* | `simulated` | `artifacts/demo/report.json` |
| Automated Python test suite (`pytest`) | [Current results](PROGRESS.md) | `measured` | `./verify --full` |
| Headless Chrome & Node dashboard checks | **14 passed** *(375 px & 1280 px, 0 overflow)* | `measured` | `node scripts/check-dashboard.mjs --browser` |

### Full benchmark (measured)

This synthetic simulation covered 240 episodes across two domains, three laws per domain, four selectors and 10 seeds (0-9). Each episode had a budget of 15, log-noise standard deviation of 0.3 and a decision threshold of 0.95. Each row shows identification on the two development laws and correct abstention on the held-out law, with 95% Wilson intervals.

| Domain | Selector | Identified (95% CI) | Held-out abstention (95% CI) |
|---|---|---|---|
| Growth | Random | 14/20, 70% (48.1-85.5%) | 1/10, 10% (1.8-40.4%) |
| Growth | Space filling | 12/20, 60% (38.7-78.1%) | 0/10, 0% (0-27.8%) |
| Growth | Query by committee | 14/20, 70% (48.1-85.5%) | 7/10, 70% (39.7-89.2%) |
| Growth | Expected information gain | 15/20, 75% (53.1-88.8%) | 3/10, 30% (10.8-60.3%) |
| Predator-prey | Random | 20/20, 100% (83.9-100%) | 9/10, 90% (59.6-98.2%) |
| Predator-prey | Space filling | 20/20, 100% (83.9-100%) | 10/10, 100% (72.2-100%) |
| Predator-prey | Query by committee | 20/20, 100% (83.9-100%) | 9/10, 90% (59.6-98.2%) |
| Predator-prey | Expected information gain | 20/20, 100% (83.9-100%) | 9/10, 90% (59.6-98.2%) |

All selectors tied on predator-prey identification. On growth, expected information gain identified one more law than random, and space filling made a wrong claim on every held-out episode.

The final invocation took **3,550.68 s** to reuse 144 checkpoints and complete 96 episodes. Total runtime across interrupted runs is unknown. Rebuilding the corrected report with `python -m axiom.eval full --out artifacts/full --resume` took **19.24 s** and reused all 240 episodes. The saved fits predate the warm-start change.

### Selector Comparison (Growth Domain, Simulated)

| Selector | Development Identified (`simulated`) | 95% Wilson Interval (`simulated`) | Held-Out Abstentions (`simulated`) | Abstention 95% Wilson (`simulated`) |
|---|---:|---:|---:|---:|
| **Expected information gain** | 5/8 (62.5%) | 30.6% to 86.3% | 1/4 (25%) | 4.6% to 69.9% |
| **Random** | 5/8 (62.5%) | 30.6% to 86.3% | 0/4 (0%) | 0.0% to 49.0% |
| **Space-filling** | 4/8 (50.0%) | 21.5% to 78.5% | 1/4 (25%) | 4.6% to 69.9% |
| **Query by committee** | 4/8 (50.0%) | 21.5% to 78.5% | 1/4 (25%) | 4.6% to 69.9% |

> **Key scientific takeaway:** Confidence intervals overlap at the 4-seed demo scale, establishing no superiority claim among selectors — BIC posteriors alone claimed a candidate law on all 4 held-out Richards episodes. A 99% chi-square fit screen (`docs/fit-screen.md`) now turns some of those claims into abstentions (1/4 for three selectors, 0/4 for random at budget 9); most Richards curves still fit a library law within the 0.3 log-noise level, so misspecification remains only partly detectable.

### Cost-aware comparison (simulated)

Run `python -m axiom.demo --config demo_robust --out artifacts/demo_robust --no-open` to replay 48 growth episodes. The new policy trades off disagreement and coverage against measurement cost and checks for consistent errors at each observation time. It abstains if removing one experiment can erase the leading law?s fit advantage over a rival. See [the method](docs/fit-screen.md).

| Budget | Development identified | Held-out Richards abstentions |
|---|---:|---:|
| 3 | 1/8 | 4/4 |
| 6 | 4/8 | 0/4 |
| 9 | 4/8 | 0/4 |

At budget 9 the 95% Wilson intervals were 21.5% to 78.5% for identification and 0% to 49.0% for held-out abstention. Each paired baseline below abstained on 1/4. The early abstentions disappeared as evidence accumulated. These four seeds give no evidence of improved structural robustness.

### Opt-in Residual-Driven Selector (Negative Result, Simulated)

`python -m axiom.demo --config demo_residual` reruns the `demo` seeds and random streams with query by committee, expected information gain and an opt-in selector that replicates the experiment whose best-law misfit exceeds the 99% chi-square level (`docs/fit-screen.md`). Budget 9:

| Selector | Development Identified (`simulated`) | Held-Out Abstentions (`simulated`) |
|---|---:|---:|
| **Residual-driven (opt-in)** | 4/8 (50.0%) | 1/4 (25%) |
| **Query by committee** | 4/8 (50.0%) | 1/4 (25%) |
| **Expected information gain** | 5/8 (62.5%) | 1/4 (25%) |

The residual rule fired in 1 of 12 episodes and matched query by committee on every budget row. At 0.3 log-noise it shows no benefit; it was not tuned to change this.

## Key Engineering Highlights & Design Tradeoffs

- **Strict one-way information boundary (`eval -> select -> hypotheses -> envs`):** Selectors receive only candidate interventions and fitted beliefs — never the hidden simulator law. Independent RNG streams isolate truth parameters, observation noise, candidate pools, and selector randomness (`src/axiom/eval/domains.py`).
- **Held-out structural misspecification testing:** Both domains include hidden laws outside the candidate library (`Richards` in population growth, `Holling III` in predator-prey), exposing how BIC posteriors behave when no candidate equation is true.
- **Deterministic replay with prefix-consistent budgets:** Bounded log-space parameter fitting refits after every whole experiment, producing reproducible episode JSON (`artifacts/demo/report.json`) with Wilson rate intervals and Student-t cost intervals.
- **Zero-dependency offline discovery notebook:** `python -m axiom.demo` compiles a single self-contained `artifacts/demo/dashboard.html` with one fixed WCAG AA paper palette, URL-fragment deep links, keyboard navigation, step-by-step posterior replay, and 375 px mobile responsiveness — requiring no server or cloud account.

## System Architecture

```mermaid
flowchart LR
    Demo[axiom.demo CLI] --> Eval[Episode & Benchmark Runner]
    Eval --> Select[Selectors: Random · Space-filling · QBC · EIG]
    Select --> Fit[Log-Space Fitting & BIC Posterior]
    Fit --> Envs[Seeded Simulators: Oscillator · Growth · Predator-Prey]
    Eval --> Envs
    Eval --> JSON[Deterministic Report & Episode JSON]
    JSON --> View[Offline Dashboard Builder]
    View --> HTML[Self-Contained HTML Replay]
```

| Path | Responsibility |
|---|---|
| `src/axiom/envs/` | Seeded damped oscillator, population growth, and predator-prey environments |
| `src/axiom/hypotheses/` | Bounded log-space parameter fitting and BIC posterior belief updates |
| `src/axiom/select/` | Random, space-filling, query-by-committee, and Monte Carlo EIG selectors |
| `src/axiom/eval/` | Episode execution, budget accounting, Wilson / Student-t intervals, benchmark runner |
| `src/axiom/dashboard.py` | Self-contained HTML/JS/SVG discovery notebook generator |
| `scripts/check-dashboard.mjs` | Zero-dependency Node + headless Chrome regression and contrast suite |

See [docs/spec.md](docs/spec.md), [docs/architecture.md](docs/architecture.md), [docs/engineering/index.md](docs/engineering/index.md), and [docs/video-notes.md](docs/video-notes.md).

## 60-Second Interactive Demo

Requires Python 3.11+ (NumPy and SciPy only; no GPU or credentials). A [devcontainer](.devcontainer/devcontainer.json) is included.

**macOS / Linux:**

```sh
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements-dev.txt && python -m pip install --no-deps -e .
python -m axiom.demo
```

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m pip install --no-deps -e .
.venv/Scripts/python -m axiom.demo
```

Use `python -m axiom.demo --no-open` in headless shells. Additional modes:

```sh
python -m axiom.demo --config smoke --out artifacts/smoke
python -m axiom.demo --config demo_predator_prey --out artifacts/predator-prey
python -m axiom.eval smoke --out artifacts/smoke
python -m axiom.dashboard artifacts/smoke --out artifacts/smoke/dashboard.html
```

**What to explore:** Open **Run replay**, press **Reset** then **Play** to watch posterior trajectories evolve per experiment, toggle **Show hidden truth**, then switch **Hidden law** to **Richards** under **Held-out truth** to watch a confident wrong claim unfold in real time.

<details>
<summary>Additional captures: Logistic replay (1440 px) and mobile layouts (390 px)</summary>

![Field notebook replaying a Logistic identification with candidate curve fits and the experiment log](docs/images/dashboard-light.png)

![Mobile 390 px notebook with stacked run pickers, replay controls and trajectory plot](docs/images/dashboard-mobile.png)

![Mobile 390 px replay of the held-out Richards episode](docs/images/dashboard-dark-mobile.png)

</details>

## Website

The `site/` folder holds a Next.js companion site: a public landing page, guest demo sign-in, a dashboard, a run library, run replay, benchmark and held-out results pages, and an AI copilot that explains replay steps. It reads the pre-computed runs in `site/data/runs/`.

![Axiom website hero with the animated constellation over layered clouds and the full benchmark figures](docs/images/site-home.png)

```sh
cd site
npm ci
cp .env.example .env.local
npm run migrate && npm run seed
npm run dev
```

`DATABASE_URL`, `BETTER_AUTH_SECRET` and `BETTER_AUTH_URL` are required. The copilot, OAuth providers, email and Turnstile turn on only when their keys in `site/.env.example` are set. Checks: `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` and `npm run e2e`.

**Look and motion.** The night-sky field notebook comes alive. The hero constellation traces itself in star by star, background stars twinkle, a comet passes now and then, and the clouds drift. Headline figures count up from zero to their measured values. Plots wipe in, and each new observation pops into place as a replay steps forward. Cards lift with an accent glow, a light grain gives the paper texture, and pages and lists ease in on scroll. Everything holds still under `prefers-reduced-motion`.

<details>
<summary>Website dashboard and run replay (1440 px)</summary>

![Website dashboard with the experiment card, saved run count and recent activity](docs/images/site-dashboard.png)

![Website run replay with step controls, budget bar and the population plot](docs/images/site-replay.png)

</details>

## Verification & Reproducibility

```sh
./verify --fast
./verify --full
node scripts/check-dashboard.mjs --browser
```

- `./verify --fast` / `--full` runs Ruff format & lint, strict Mypy, documentation/hygiene/diff/commit guards, and the Pytest suite (use `bash ./verify --fast` on Windows PowerShell).
- `node scripts/check-dashboard.mjs --browser` verifies embedded JS syntax, WCAG AA palette contrast, replay controls, filters, URL-fragment roundtrip, and 375 px / 1280 px overflow in headless Chrome.
- Full verification status is tracked in [PROGRESS.md](PROGRESS.md).

## Scope & Limitations

- Synthetic simulation only; no physical lab data or general scientific-discovery claim.
- Candidate libraries use fixed parameter bounds and known observation-noise scale; symbolic law discovery and structure-robust abstention remain future research work.
- Flat per-experiment cost model with fixed measurement times; selectors choose initial conditions.
- The demo uses four seeds. Even the full benchmark has only ten held-out episodes per domain and selector, so the intervals are wide.
- Dashboard is a static replay of generated artifacts; automated checks verify layout, contrast, keyboard navigation, and ARIA attributes, while manual screen-reader testing remains outside CI.
