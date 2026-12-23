# Validation — Step 1.5

- [x] Typing `/pr-draft` on a feature branch prints a title (under 70 characters) and a body with `## Summary`, `## Test plan`, and the attribution line. Verified on `feature/phase-1-4-frontend-skeleton` and this branch.
- [x] It reads the branch's own spec folder under `specs/` when one exists. Verified on both branches above; the instructions read it conditionally ("if present"), so a missing folder is skipped rather than failed.
- [x] It does not run `git push` or `gh pr create`. Verified on both runs above — no such tool call was made.
