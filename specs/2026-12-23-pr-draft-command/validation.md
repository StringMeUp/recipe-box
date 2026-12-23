# Validation — Step 1.6

- [ ] Typing `/pr-draft` on a feature branch prints a title (under 70 characters) and a body with `## Summary`, `## Test plan`, and the attribution line.
- [ ] It reads the branch's own spec folder under `specs/` when one exists, and doesn't fail when one doesn't.
- [ ] It does not run `git push` or `gh pr create`.
