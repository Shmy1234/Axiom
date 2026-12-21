# Simulated growth rejection study

[Protocol frozen in c4b1025](rejection-protocol.md) | [Results](rejection-results.md) | [Trial records](rejection.jsonl)

## What changed

This opt-in evaluation replaces the total residual test with a test of
replicate means. Five observations per time point let us remove the
within-time noise sum of squares. A systematic departure can then stand
out more clearly, but models that closely approximate an omitted law
can still pass. The production selector and inference defaults are unchanged.

| Outcome per 100 trials | Raw BIC | Current | Means | Means minus current, percentage points (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Logistic identified | 70 | 68 | 69 | +1 [-4.3, 6.2] |
| Gompertz identified | 91 | 90 | 90 | 0 [-6.2, 6.2] |
| Richards falsely selected as a library law | 58 | 58 | 55 | -3 [-9.4, 3.8] |
| Monomolecular falsely selected as a library law | 78 | 67 | 56 | -11 [-23.1, 2.2] |

All 400 completed, none skipped or invalid. Both screens lost correct
identifications relative to raw BIC. No policy made a confident wrong
control selection. The means screen falsely abstained on 31 logistic
and 10 Gompertz trials. It reduced false selections compared with raw BIC
on monomolecular growth by 22 points (paired interval 9.1 to 32.7).
The Richards change against raw BIC and both comparisons against the
current screen are inconclusive. No superiority claim follows.

## Reading the tables

BIC weights normalize over logistic and Gompertz alone. Even after the
means screen, the accepted Richards predictions averaged 0.99469 confidence
and zero accuracy. The strongest relative fit can still be wrong in
absolute terms. Rejection changes coverage without recalibrating weights.

Each curve is tabulated as count, mean maximum weight and observed accuracy
within each bin. Empty bins have no estimate. All includes every valid fit.
Policy columns include only accepted trials, so below-threshold bins are
empty by design. The control top-label Brier equals the binary class Brier
by symmetry. For held-out laws the target of the diagnostic is always zero.
There is no unknown-class weight to score with multiclass log loss.
Inapplicable event counts are structural zeros. Intervals concern changes
within each simulated family, conditional on the design. Each change uses
the same seed on both sides and counts discordant pairs in each direction.

## CPU reproduction

From the repository root with the pinned development environment active,
use a fresh output path. Repeat the first line to resume an interrupted run.

```sh
python -m axiom.eval.rejection study.jsonl
python -m axiom.eval.rejection_report study.jsonl
python -m axiom.eval.rejection_audit study.jsonl
python -m axiom.eval.rejection_audit docs/rejection.jsonl
```

Every row holds the family, seed, two log residual sums of squares,
within-time sum of squares, choices in raw/current/means order, CPU seconds
and error type. Null denotes no choice. Resume checks the manifest prefix
and decision consistency. Use a new path after changing code or protocol.
The audit independently regenerates trajectories and log observations,
refits through the regular fit API, checks residuals, and tests the mean
curve directly with a chi-square survival probability. It shares the
optimizer, so it cannot establish global optimality. It fails on missing
fits even though the report retains them in counts.

Measured on Windows with Python 3.11.9, NumPy 2.4.6 and SciPy 1.17.1.
Summed process CPU was 30.344 seconds for the 400 shared trials, excluding
checkpoint I/O, reporting and audit. Per-row timers have coarse resolution.
CPU and floating-point details can vary by machine.

Only one initial population, noise level and fixed schedule were studied.
Richards includes shapes near logistic. This does not test robustness to
unknown variance, dependent noise, adaptive choices, predator-prey dynamics
or real data. The earlier 240 episodes used a different design.
