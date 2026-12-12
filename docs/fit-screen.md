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
