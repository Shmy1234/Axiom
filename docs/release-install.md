# Axiom offline package

Synthetic CPU-only simulation. All scientific figures are simulated; runtimes are measured.
Licensed under Apache-2.0 (see LICENSE).

## View without installing
Open `notebook/demo.html`, `notebook/residual-comparison.html` or `notebook/robust-comparison.html` in a browser.
They are self-contained, need no server or network, and replay recorded runs.

## Install offline
The bundled wheels match the Python version and platform in the archive name.

```
python -m venv .venv
.venv\Scripts\python -m pip install --no-index --find-links wheels axiom
```

On Linux or macOS use `.venv/bin/python`; other platforms need numpy and scipy wheels from another source.

## Run
```
.venv\Scripts\python -m axiom.demo --config smoke --out out --no-open
.venv\Scripts\python -m axiom.demo --config demo --out out
.venv\Scripts\python -m axiom.demo --config demo_residual --out out-residual
.venv\Scripts\python -m axiom.demo --config demo_robust --out out-robust
```

`smoke` takes seconds, `demo` about 30 s on a laptop CPU. Each run writes
`dashboard.html`, `report.json` and per-episode JSON. An invalid `--config`
exits with a usage error.
