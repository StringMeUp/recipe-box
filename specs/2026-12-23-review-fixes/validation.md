# Step 1.6: Review fixes: validation

```bash
git diff --name-only main...HEAD
grep -c '^### ' specs/roadmap.md
grep -nE 'step 1\.5|20 steps|21 steps|1\.1–1\.5' README.md
ls specs | grep 2026-12-24
cd backend && pytest
```

- [x] The diff lists only `specs/`, `README.md`, `CLAUDE.md`, `.env.example` and `backend/tests/test_config.py`
- [x] The roadmap has 22 steps, step 1.6 is Review fixes, and 1.7 is Tests in CI
- [x] The README grep prints nothing
- [x] No spec folder is dated 2026-12-24, and `git log --follow` still shows the history of the renamed files
- [x] `pytest` passes, including the new config tests; each one fails if the rewrite or the split is broken
- [x] Every ticked box in 1.1–1.4 was run in this step or confirmed by the user
- [x] CLAUDE.md says the no-attribution rule is about commits, and `/pr-draft` is unchanged
