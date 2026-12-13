# Axiom progress

## Current state, 13 December 2026

- Released v0.1.1 on `main`. The full 240-episode benchmark is complete and reported in `README.md`; structural robustness of the opt-in robust selector remains an open research limit.
- Branch `redesign/site` adds the Next.js web app in `site/` with Better Auth, Postgres/Drizzle workspace library, step-cited episode copilot, drifting night clouds with constellations scenery, 48 seeded growth episodes, and a site CI workflow.
- Local verification passes: `./verify --fast`, `site` lint, typecheck, unit tests, production build, Playwright E2E, axe, and mobile Lighthouse (Perf 100, Accessibility 100), with light/dark desktop and phone screenshots in `site/docs/screenshots/`.
- Older session notes were removed to keep this file short. Read them with `git log -p -- PROGRESS.md`.

## Next

- Owner review of the draft PR on `redesign/site`, add the `protected-change` label for `.github/workflows/site.yml` and `site/package-lock.json`, and configure deployment secrets (Neon `DATABASE_URL`, `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `OPENAI_API_KEY`, and optional OAuth/Resend/Turnstile/Cron keys).
