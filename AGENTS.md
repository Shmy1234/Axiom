<!-- factory-template: v1 -->
# Axiom

Budget-constrained scientific discovery and experiment selection. Status: implementation. Context: `docs/context.md`. Spec: `docs/spec.md`. Architecture: `docs/architecture.md`. Decisions: `docs/adr/`.

## Start of every session
1. Read `PROGRESS.md` and run `git log -10 --oneline`.
2. Run `./verify --fast`. If it is red before you change anything, stop and report.
3. Work only on the GitHub issue you were given (`gh issue view <N>`). One issue per session.

## Commands
- `./verify --fast`: format, lint, types, tests, docs check (run before every commit)
- `./verify --full`: everything in fast + guard against `main` + artifacts in `artifacts/verify/` (run before a PR)
- Environment: open in a Codespace or devcontainer (`.devcontainer/devcontainer.json` installs the toolchain). Variables: `.env.example`, explained in `docs/environment.md`.
- Setup: `python -m venv .venv`, then `.venv/Scripts/python -m pip install -r requirements-dev.txt` and `pip install --no-deps -e .` (Linux/CI: `.venv/bin/python`)
- One test file: `.venv/Scripts/python -m pytest tests/<file> -q`
- Pending acceptance tests for real: `.venv/Scripts/python -m pytest --runxfail acceptance/ -q`

## Layout
- `src/axiom/envs/`: controllable environments (hidden ground truth, seeded noise, budget)
- `tests/`: implementer-owned unit and property tests
- `acceptance/`: human-owned acceptance tests (protected)
- `docs/`: `docs/spec.md`, `docs/architecture.md`, `docs/adr/`
- `scripts/`: `scripts/guard.py` and `scripts/protected-paths.txt` (protected)

## Boundaries
- Dependency direction `eval -> select -> hypotheses -> envs`; `envs` imports none of them.
- Randomness only via a generator owned by the instance and seeded at construction.
- Acceptance tests marked pending (`xfail(strict=True)`) are activated by the human. When your work makes them pass, CI shows XPASS(strict): report that they are ready for activation; do not edit them.

## Rules
- Follow `docs/engineering/index.md`: SOLID, one-way dependencies, size limits, language standards.
- No comments or docstrings in code. Names, types and small functions carry intent; rationale goes in `docs/` and ADRs.
- No AI attribution and no invisible Unicode in files, commits or PR text (`./verify` checks both).
- Configuration only through the environment variables in `.env.example`; never commit secrets or `.env`.
- Write the failing test first (`tdd` skill). Smallest diff that passes. Refactors are separate tickets.
- Never edit paths listed in `scripts/protected-paths.txt` (acceptance tests, CI, tool configs, lockfiles, this file). If one looks wrong, stop and say why.
- Touch only the files the issue allows. No new dependency without approval in the issue.
- Never claim a result you did not measure. Label results as simulated, estimated or measured.
- Inject time, randomness and I/O; no ambient `now()` or unseeded randomness in core logic.
- Ask before anything public, destructive or irreversible. Never merge, release or push to `main`.
- Before ending: rewrite `PROGRESS.md`, commit on the task branch, put the verify summary in the PR body.

## Lessons
<!-- One line per repeated mistake, added by retro, pruned at each milestone. -->
