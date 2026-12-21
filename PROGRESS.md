# Axiom progress

## 21 December 2026

- Issue #40 adds an opt-in [simulated rejection study](docs/rejection.md) on top of main 7869491. Protocol and seed manifest committed in c4b1025 before measurements.
- All 400 pairs completed and passed independent reconstruction using the production fitter. No skipped or invalid trials. The replacement still selected falsely on 55 Richards and 56 monomolecular trials out of 100 each. Neither difference against the current screen excludes zero.
- The default inference path and previous 240-episode benchmark are unchanged. Unknown noise and adaptive designs remain untested in this study.
- Issue #42 fixes checkpoint collisions on the same branch. Each write now exclusively creates a temporary file beside the destination and closes it before replacement. Regression tests cover unrelated siblings, .partial destinations, failed writes and replacements, cleanup and retry. The protocol and recorded trials are unchanged.
- Next step is owner review. Reproduction commands, CPU accounting and limits are in the study notes. Prior site and release notes remain in Git history.
