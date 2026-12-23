# Step 1.6: Review fixes: requirements

- **Branch:** `feature/phase-1-6-review-fixes`

## Context
A review of steps 1.1–1.5 found no broken code, but loose ends: the README still counts steps from before the PR draft command became step 1.5, two spec folders carry a date after the day they were written, the validation checklists of 1.1–1.4 are unticked although the steps have ✅, the `DATABASE_URL` rewrite has no test, and CLAUDE.md's "no AI attribution" rule reads as if it also forbids the attribution line `/pr-draft` adds to pull requests.

## In scope
- **Roadmap:** add step 1.6 Review fixes (Wed 23 Dec); Tests in CI becomes 1.7; "21 small steps" becomes 22.
- **README:** 22 steps; Phase 1 is 1.1–1.7; `.github/` and the CI sentence in Tests say step 1.7.
- **Spec dates:** `git mv` `specs/2026-12-24-backend-skeleton` and `specs/2026-12-24-frontend-skeleton` to `2026-12-23-…`.
- **Checklists:** rerun the command-line checks of 1.1–1.4 and tick the ones that pass. Browser and personal checks stay unticked until the user confirms them.
- **Test:** `backend/tests/test_config.py` for the `DATABASE_URL` rewrite (`postgres://`, `postgresql://`, already `postgresql+psycopg://`) and the `CORS_ORIGINS` split.
- **CLAUDE.md:** say that "no AI attribution" is about commits; the PR line from `/pr-draft` stays.
- **`.env.example`:** fix the header comment, which says Docker Compose reads the file (it doesn't yet).

## Out of scope
- The CI workflow (step 1.7).
- Test-database migrations for phase 2 (decided in step 2.1).
- The `httpx2` deprecation warning from Starlette: harmless now.
- Older specs that mention "step 1.5" for CI or "20 steps" (1.1, 1.3, 1.4): they record what was true when they were written, so they stay.

## Decisions
- **A numbered roadmap step**, per the user's choice, so it follows the same spec, branch and PR loop as every other step.
- **Folders are renamed** to the date the spec was written, as CLAUDE.md says.
- **A checkbox is ticked only after the check has run**: by Claude now, or confirmed by the user.
- **The PR attribution line stays.** The README already says the code is written with Claude Code. Only commits stay free of AI attribution.
