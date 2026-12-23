# Step 1.6: Review fixes: validation

```bash
git diff --name-only main...HEAD
grep -c '^### ' specs/roadmap.md
grep -nE 'step 1\.5|20 steps|21 steps|1\.1–1\.5' README.md
ls specs | grep 2026-12-24
cd backend && pytest
```

- [ ] The diff lists only `specs/`, `README.md`, `CLAUDE.md`, `.env.example` and `backend/tests/test_config.py`
- [ ] The roadmap has 22 steps, step 1.6 is Review fixes, and 1.7 is Tests in CI
- [ ] The README grep prints nothing
- [ ] No spec folder is dated 2026-12-24, and `git log --follow` still shows the history of the renamed files
- [ ] `pytest` passes, including the new config tests; each one fails if the rewrite or the split is broken
- [ ] Every ticked box in 1.1–1.4 was run in this step or confirmed by the user
- [ ] CLAUDE.md says the no-attribution rule is about commits, and `/pr-draft` is unchanged
