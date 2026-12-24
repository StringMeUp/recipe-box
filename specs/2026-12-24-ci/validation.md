# Step 1.7: Tests in CI: validation

```bash
git diff --name-only main...HEAD
cd backend && pytest
cd frontend && npm test && npm run build
```

- [ ] The diff lists only `specs/`, `README.md` and `.github/workflows/ci.yml`
- [ ] Backend and frontend tests and the build still pass locally
- [ ] On the pushed pull request, both jobs run and are green (user confirms, or `gh run list`)
- [ ] A deliberately failing test makes its job red: tried on a throwaway commit that is then reverted, not merged (user confirms)
- [ ] The backend job's log shows the tests ran against `recipes_test` on the Postgres 17 service
- [ ] No secret is used or printed by the workflow
