# Axiom progress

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
