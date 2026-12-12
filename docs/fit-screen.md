# CPU release decision

Read upstream source at the cached revisions on 2026-12-12. All three repositories
were unarchived. Dates below are cached last pushes. No code or dependencies imported.

- astroautomata/PySR a306393 (Apache-2.0, Dec 7), pysr/sr.py,
  PySRRegressor.fit/get_best/predict. Benchmark later on fixed training data.
  Julia, Python and iterative population search add CPU and installation costs.
- cavalab/srbench 2aabbb6 (GPL-3.0, Oct 15), experiment/evaluate_model.py,
  evaluate_model. Adopt separate training and evaluation as a design principle.
  Defer the Python sklearn estimator suite and repeated CPU fits to external comparisons.
- meta-pytorch/botorch 4e860b7 (MIT, Dec 8), botorch/acquisition/analytic.py,
  ExpectedImprovement.forward. Defer Torch and GP fitting. Improvement over an
  incumbent differs from information about discrete laws. CPU is sufficient for
  small pools with the existing seeded mutual information scorer.

## Contract and tests

All proposals share measurement times and cost. The episode checks affordability
before drawing a pool. Preserve relative BIC weights for selection. At each prefix
compare the winning fitted log RSS divided by known noise variance with the 99th
percentile of chi-square at the scalar observation count. This conservative screen
uses independent Gaussian log errors without subtracting fitted parameters.
It is a heuristic under adaptive sampling and nonlinear fitting, not a calibrated
probability of discovery. A plausible omitted family can still pass.

Fit once, retain the check on each step, and require it alongside confidence for
the terminal claim, budget slices and sustained identification. Never read truth
in the decision path. Replay the recorded rejection only at resolution. Test a
confident omitted Richards law, supported logistic control, prefix consistency,
empty budget and serialized evidence. Keep historical records readable.

## Residual-driven selector (opt-in)

`fit` records, per past experiment, the best-posterior law's squared log
residual over noise variance. `ResidualSelector` divides each by the 99%
chi-square quantile for that experiment's value count. If any exceeds 1 it
picks the pool candidate nearest (log initial conditions) the worst
experiment, replicating the misfit region; otherwise it defers to query by
committee. Misaligned residuals and empty pools raise. It runs only in
`python -m axiom.demo --config demo_residual`, paired with QBC and EIG on the
`demo` seeds and streams; the notebook lists only selectors present in a run.

Result (simulated, 2026-12-12): the rule fired in 1 of 12 episodes and every
budget row matched QBC (held-out abstention 1/4 at budget 9). At 0.3
log-noise single-experiment misfit rarely clears the 99% level, so this
policy shows no benefit at demo scale.

## Cost-aware policy and time-bias screen

For each sampled initial state the robust policy considers the original
measurement grid and every other point starting at the first. The demo
therefore offers five measurements for 1.5 units or three for 1.3. Unaffordable
options are removed before selection. The score adds the distance to the
nearest earlier log initial state (one before the first observation) to the
sum of between-law variances in log predictions, then divides by cost.
All fitted candidates have equal weight so a collapsed posterior cannot
silence an alternative. Ties follow pool order.

The pooled fit check and posterior threshold still apply. For the posterior
leader, group signed log errors by series and measurement time. Divide each
sum by the known log-noise SD times the square root of its count. Reject if
any absolute score exceeds the standard normal quantile at 1 - 0.01/(2m)
for m groups. This is a heuristic. Fitting on the same data, adaptive selection
and repeated looks prevent a calibrated episode-level false-alarm claim.

For each rival, subtract the leader's squared log error from the rival's
squared log error for each experiment, summing over its observations.
Remove the largest margin. The remaining sum must be positive for every
rival. This checks whether one experiment alone can determine the winner.
Fits stay fixed, so the check cannot detect every influential observation
or distinguish an omitted family that consistently resembles the leader.

The comparison holds truth, initial-state pool and noise seeds fixed. Shorter
schedules consume fewer noise draws, so individual observations can differ.
Budget rows are prefixes of one run to budget 9. The comparison measures the
combined policy and screen. It cannot isolate either contribution. The
low-noise Richards regression test is a controlled stress case separate from
the 0.3-noise benchmark. No held-out labels enter either selection or screening.
