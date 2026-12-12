# Axiom video walkthrough notes

Reference notes for the YouTube walkthrough. Every number below comes from `artifacts/demo/report.json`, `README.md`, and the current repository code.

## Exact demo command

One command runs the seeded growth benchmark (`demo` config) and opens the self-contained offline dashboard (`artifacts/demo/dashboard.html`):

```powershell
.venv/Scripts/python -m axiom.demo
```

On macOS / Linux (with `.venv` activated):

```sh
python -m axiom.demo
```

Headless option (writes the file without opening a browser):

```sh
python -m axiom.demo --no-open
```

## Walkthrough click path (1440 px)

1. Start on **Run replay** in `artifacts/demo/dashboard.html`. It opens on a development episode (`Population growth`, `Logistic`, `Expected information gain`, seed `0`, showing all 6 experiments).
2. Click **Reset** to return to Step 1 of 6. Note that **Decision** reads `Pending` and the posterior plot starts from the uniform `0.50 / 0.50` prior.
3. Click **Play** (or step with **Next step**) to watch each experiment's measurement dots arrive, the fitted Logistic and Gompertz curves update from observations through that step, the posterior trajectory move, and the final verdict (`identified`) settle on step 6.
4. Toggle **Show hidden truth** to compare candidate fits against the dashed simulator curve, and point to **Candidate equations and fits** for the differential equations, fitted parameters, and log RSS.
5. Switch **Hidden law** to **Richards** (or jump to **Outcomes** -> **Held-out truth** and pick a Richards episode). Click **Reset**, then **Play** to watch the posterior converge to `1.000` on `Logistic` and settle on `wrong law claimed`, alongside the held-out caveat.
6. Scroll to **Selector comparison** to show identification rates, held-out abstention rates, 95% Wilson intervals, and the **Identification cost** table across all four selectors.

## Numbers to say on camera

1. **48 episodes across 4 selectors** (`Random`, `Space-filling`, `Query by committee`, `Expected information gain`), with **8 development episodes** and **4 held-out episodes** per selector over seeds 0 to 3 at budget 9 cost units, noise SD 0.3, and posterior threshold 0.95 (**simulated**; source: `src/axiom/eval/benchmark.py`, `artifacts/demo/report.json`).
2. **5/8 (62.5%, 95% Wilson interval 30.6% to 86.3%)** development laws identified by Expected Information Gain and Random vs **4/8 (50.0%, 95% Wilson interval 21.5% to 78.5%)** by Space-filling and Query by Committee. The overlapping intervals establish no difference between selectors at this demo size (**simulated**; source: `artifacts/demo/report.json`, `README.md`).
3. **0/4 (0.0%, 95% Wilson interval 0.0% to 49.0%)** held-out abstentions across all four selectors at budget 9: every baseline selector claimed a candidate law on every held-out Richards episode (**simulated**; source: `artifacts/demo/report.json`, `README.md`).
4. **6.2 s** growth demo benchmark runtime on Windows, CPU-only with NumPy and SciPy and no network calls or GPU (**measured**; source: `artifacts/demo/report.json` `runtime_seconds`, `README.md`).
5. **284 pytest tests** and **13 headless Chrome dashboard checks** passing in automated verification (**measured**; source: `./verify --full`, `node scripts/check-dashboard.mjs --browser`).

## One design idea worth highlighting

**Enforced information boundary plus held-out misspecification testing.** The package enforces a one-way dependency flow (`eval -> select -> hypotheses -> envs`): selectors only receive candidate experiments and fitted beliefs, never the hidden truth, and independent seed streams separate truth parameters, measurement noise, candidate pools, and selector randomness (`src/axiom/eval/domains.py`). Including held-out laws outside the candidate library (`Richards` in growth, `Holling III` in predator-prey) makes the core failure mode visible in the replay: a `1.000` BIC posterior only identifies the closest candidate *within* the library, not ground truth.
