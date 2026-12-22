# Axiom

Axiom chooses which simulated experiment to run next on a fixed budget. It fits competing growth laws to noisy measurements and can abstain when the evidence is weak. What happens when the true law is missing from the library?

**Testing replicate means still left more than half the held-out trials with a wrong selection.** In 400 paired simulations, the proposed screen accepted a library law on 55 of 100 Richards trials and 56 of 100 monomolecular trials. Neither comparison establishes an improvement over the current screen. The default stays unchanged.

| Held-out truth | Current false selections | Replicate means | Paired change in percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| Richards | 58/100 | 55/100 | -3 [-9.4, 3.8] |
| Monomolecular | 67/100 | 56/100 | -11 [-23.1, 2.2] |

Both intervals include zero. The other 200 trials used logistic and Gompertz controls. The screen changes which predictions survive, but leaves the relative model weights alone. Among accepted Richards trials the average winning weight was **99.469%**, with **zero correct selections**. Both candidates were wrong by construction.

[Frozen design and seeds](docs/rejection-protocol.md) · [Reliability tables](docs/rejection-results.md) · [Interpretation and CPU reproduction](docs/rejection.md) · [400 simulated records](docs/rejection.jsonl)

## Three highlights

- **Experiment selection.** Compare random, space-filling, query by committee and expected information gain on the same seeded tasks. Each choice spends budget on a whole experiment.
- **Offline replay.** Step through noisy observations, fitted trajectories and decisions in one HTML file. Reveal the hidden curve to see where a candidate looks convincing.
- **Auditable results.** Inspect per-episode JSON and budget-specific Wilson intervals. In the separate rejection study, compare policies on identical observations and replay each seed.

## Run a CPU demo

From a checkout with Python 3.11, create a fresh environment. In Windows PowerShell, replace the activation line with `.\.venv\Scripts\Activate.ps1`. Installation needs access to the packages. The simulation and HTML replay run offline without credentials.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -c requirements-dev.txt .
python -m axiom.demo --config smoke --out out --no-open
```

Open `out/dashboard.html` directly. Under **Run replay**, select **Richards**, reset the replay, step forward and toggle **Show hidden truth**. Copy just the HTML to another directory to try it offline. Use `python -m axiom.dashboard out --out replay.html` to rebuild from `out/report.json` and `out/episodes/`.

| Simulation | Scope | What it measures |
| --- | --- | --- |
| Smoke | 24 growth episodes, seeds 0–1, budget 4.5 | Quick installation and replay check |
| Default demo | 48 growth episodes, seeds 0–3, budget 9 | Interactive selector comparison |
| Earlier benchmark | 240 episodes across growth and predator-prey, seeds 0–9, budget 15 | Identification and abstention under adaptive selection |
| Paired rejection study | 400 growth trials, one fixed schedule, five replicates, budget 15 | Final inference with known log-noise SD 0.3 |

The CLI demo and the paired study are separate experiments. In the earlier benchmark, query by committee abstained on 7 of 10 Richards episodes. Ten held-out cases per selector and domain give wide intervals. The paired study cannot establish performance under adaptive sampling, unknown noise or real laboratory conditions.

![Offline field notebook with fitted curves and the experiment log](docs/images/dashboard-dark.png)

[Two-minute walkthrough](docs/media/walkthrough.mp4) · [Captions](docs/media/walkthrough.srt) · [Credits](docs/media/walkthrough-credits.md)

## Related work

[Pyro OED](https://docs.pyro.ai/en/stable/contrib.oed.html) provides expected information gain estimators for probabilistic models. Axiom uses information gain as one of four baseline strategies and scores their decisions against hidden simulators. [SINDy](https://www.pnas.org/doi/10.1073/pnas.1517384113) uses sparse regression to find terms in governing equations. Axiom fits parameters of complete, predefined laws, which makes it possible to deliberately leave out the true law and count false claims.

## Reproduce and contribute

See the [contributor guide](docs/contributing.md) for pinned setup, CLI recovery, browser checks and verification, the [architecture](docs/architecture.md) for dependency boundaries and [PROGRESS](PROGRESS.md) for the latest measured checks.

<details>
<summary>Earlier simulated benchmarks and negative results</summary>

### Earlier 240-episode benchmark (simulated)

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

### Default growth demo (simulated, budget 9)

| Selector | Development Identified (`simulated`) | 95% Wilson Interval (`simulated`) | Held-Out Abstentions (`simulated`) | Abstention 95% Wilson (`simulated`) |
|---|---:|---:|---:|---:|
| **Expected information gain** | 5/8 (62.5%) | 30.6% to 86.3% | 1/4 (25%) | 4.6% to 69.9% |
| **Random** | 5/8 (62.5%) | 30.6% to 86.3% | 0/4 (0%) | 0.0% to 49.0% |
| **Space-filling** | 4/8 (50.0%) | 21.5% to 78.5% | 1/4 (25%) | 4.6% to 69.9% |
| **Query by committee** | 4/8 (50.0%) | 21.5% to 78.5% | 1/4 (25%) | 4.6% to 69.9% |

> **Key scientific takeaway:** Confidence intervals overlap at the 4-seed demo scale, establishing no superiority claim among selectors — BIC posteriors alone claimed a candidate law on all 4 held-out Richards episodes. A 99% chi-square fit screen (`docs/fit-screen.md`) now turns some of those claims into abstentions (1/4 for three selectors, 0/4 for random at budget 9); most Richards curves still fit a library law within the 0.3 log-noise level, so misspecification remains only partly detectable.

### Cost-aware comparison (simulated)

Run `python -m axiom.demo --config demo_robust --out artifacts/demo_robust --no-open` to replay 48 growth episodes. The new policy trades off disagreement and coverage against measurement cost and checks for consistent errors at each observation time. It abstains if removing one experiment can erase the leading law's fit advantage over a rival. See [the method](docs/fit-screen.md).

| Budget | Development identified | Held-out Richards abstentions |
|---|---:|---:|
| 3 | 1/8 | 4/4 |
| 6 | 4/8 | 0/4 |
| 9 | 4/8 | 0/4 |

At budget 9 the 95% Wilson intervals were 21.5% to 78.5% for identification and 0% to 49.0% for held-out abstention. Each paired baseline in the default demo except random abstained on 1/4. The early abstentions disappeared as evidence accumulated. These four seeds give no evidence of improved structural robustness.

### Opt-in Residual-Driven Selector (Negative Result, Simulated)

`python -m axiom.demo --config demo_residual` reruns the `demo` seeds and random streams with query by committee, expected information gain and an opt-in selector that replicates the experiment whose best-law misfit exceeds the 99% chi-square level (`docs/fit-screen.md`). Budget 9:

| Selector | Development Identified (`simulated`) | Held-Out Abstentions (`simulated`) |
|---|---:|---:|
| **Residual-driven (opt-in)** | 4/8 (50.0%) | 1/4 (25%) |
| **Query by committee** | 4/8 (50.0%) | 1/4 (25%) |
| **Expected information gain** | 5/8 (62.5%) | 1/4 (25%) |

The residual rule fired in 1 of 12 episodes and matched query by committee on every budget row. At 0.3 log-noise it shows no benefit; it was not tuned to change this.

</details>
