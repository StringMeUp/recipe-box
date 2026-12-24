# Step 1.7: Tests in CI: validation

```bash
git diff --name-only main...HEAD
cd backend && pytest
cd frontend && npm test && npm run build
```

- [x] The diff lists only `specs/`, `README.md`, `.github/workflows/ci.yml` and `backend/tests/test_config.py`
- [x] Backend and frontend tests and the build still pass locally
- [x] With CI's settings on the Mac (a Postgres 17 holding only `recipes_test`, `DATABASE_URL` naming `recipes`, `CORS_ORIGINS` set), `pytest` passes; with that database stopped, the health test fails
- [x] On the pushed pull request, both jobs run and are green (user confirmed, PR #8)
- [x] A deliberately failing test makes its job red: tried on a throwaway commit that is then reverted, not merged (user confirmed)
- [x] The backend job's log shows the tests ran against `recipes_test` on the Postgres 17 service (user confirmed)
- [x] No secret is used or printed by the workflow
