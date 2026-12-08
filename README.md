# Axiom

Budget-constrained scientific discovery: an experiment-selection system that chooses which measurements best distinguish competing scientific laws, and abstains when the evidence is insufficient.

## Problem

Many different equations can explain the same observations, and ordinary equation fitting does not establish which underlying law is correct. Real experiments are expensive, noisy and limited, so the choice of *which* experiment to run next matters as much as how the data is fitted.

## Target Audience

Scientific ML researchers, physicists, mathematicians, computational scientists, and R&D groups that design costly experiments.

## Proposed Solution

Generate competing symbolic hypotheses, fit their parameters, and repeatedly select the next intervention that best discriminates between them given its measurement cost. The system explicitly models the possibility that none of the candidate hypotheses is correct, and abstains instead of claiming a discovery.

## Core Technical Contribution

A cost-aware, robust experiment-selection method that accounts for structural uncertainty (an inadequate hypothesis set), evaluated on controllable dynamical-system environments with seed-controlled, held-out equation families.

## Planned Technology

- **Required core:** Python, NumPy, SciPy, SymPy, PyTorch or JAX, CPU-friendly synthetic dynamical-system simulators.
- **Optional extensions:** small learned selection policies, real-model baselines where accessible, TypeScript visualizations.

No physical experiments or frontier-model training are required.

## Research Direction

Can an experiment-selection method that explicitly accounts for cost and structural uncertainty recover scientific laws with fewer measurements than existing experimental-design approaches? Planned baselines are PySR, random selection, space-filling designs, query-by-committee, Bayesian expected information gain and robust Bayesian experimental design. Any claims will be limited to the tested domains and assumptions.

## Development Status

**Planning.** No implementation exists yet.

## Roadmap

1. Controllable simulation environments with interventions and measurement costs.
2. Hypothesis generation and parameter fitting, plus reproduction of baselines.
3. Cost-aware, structure-robust experiment selection with abstention.
4. Held-out equation-family evaluation with repeated trials and confidence intervals.
5. Paper.

## Portfolio

[sahilregonda.com/axiom](https://sahilregonda.com/axiom) (planned; this page does not exist yet).
