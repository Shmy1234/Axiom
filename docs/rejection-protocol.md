# Frozen simulated rejection study (issue 40)

## Test manifest

Inclusive integer ranges, in order, one independent trial per seed.

| Truth | First | Last |
| --- | ---: | ---: |
| logistic | 40000000000 | 40000000099 |
| gompertz | 40000000100 | 40000000199 |
| richards | 40000000200 | 40000000299 |
| monomolecular | 40000000300 | 40000000399 |

No training or tuning. These master seeds exceed earlier demo and benchmark
indices and their uint32 stream seeds. For each seed use NumPy default_rng
for independent uniform draws in order, rate [0.12,0.6), capacity [300,900),
Richards shape [0.2,2.5) only for Richards. For noise use default_rng(seed + 10000).
Use repository growth equations plus held-out first-order saturation
K + (N0 - K) exp(-rate t). Neither held-out law enters the two-law library.
This isolates final inference on cheap analytic trajectories, excluding
adaptive selection and numerical predator-prey integration.

## Paired intervention

Five identical runs at N0=10, times 1 through 20 inclusive, independent
Gaussian log errors SD 0.3. Cost 5 x 3 = 15. Fit each library candidate once
to all 100 log observations with the repository solver. No early stop.
All policies require maximum BIC weight >= 0.95. Raw has no other gate.
Current requires minimum RSS / 0.09 <= chi-square 99th percentile (100 df).
Replacement requires (minimum RSS - within-time replicate sum of squares)
 / 0.09 <= chi-square 99th percentile (20 df). Subtraction removes pure
noise variation irrelevant to comparing predicted means. This equals five
times the squared error of the fitted log curve against timewise log means,
scaled by noise variance. At the true parameters this has 20 df under a
correct model. Global minimization can only reduce it. Both screens are
conservative under those assumptions, subject to numerical optimization.
See [NIST on replicated lack of fit](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd446.htm).
Here variance is known, so no estimated pure-error denominator is needed.

## Accounting

Report each family separately. Identification (correct selection on controls),
false confident selection (any wrong selection), coverage (selection),
false abstention (control rejection), and correct held-out rejection use
all 100 trials. Missing or nonfinite fits invalidate the entire pair,
count as no selection and no success, and are reported separately from
abstentions. No replacements. For each binary endpoint report changes
against both baselines with conservative pointwise 95% intervals obtained
by differencing simultaneous 97.5% exact binomial intervals for gain and
loss probabilities (Bonferroni). No pooled winner or multiplicity claim.

On valid trials bin maximum BIC weight by [0.5,0.6), [0.6,0.7), [0.7,0.8),
[0.8,0.9), [0.9,0.95), [0.95,1]. Report support, mean confidence and
fraction of correct top labels before and after each gate. Score shared
control probabilities by binary Brier and natural log loss (stable log odds,
no clipping). Held-out truth has no probability in the library. Report
top-label Brier against actual correctness as an open-set diagnostic for
all families. Rejection supplies no probability. Record per-trial process
CPU time for generation, shared fitting and three decisions together.
