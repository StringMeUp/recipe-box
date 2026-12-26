# Step 9.5: Deploy from CI: validation

```bash
bash .github/scripts/deploy_test.sh
shellcheck .github/scripts/*.sh
gh secret list
```

Before the commit:
- [x] `deploy_test.sh` passes all six cases (the four planned plus a wrong hook and a deploy that never finishes). Breaking the script on purpose (no `&ref=`, `build_failed` treated as fine) made it fail
- [x] `shellcheck` 0.12.0 and `actionlint` are clean locally (installed with Homebrew)
- [x] `gh secret list` shows `RENDER_API_DEPLOY_HOOK`, `RENDER_SITE_DEPLOY_HOOK` and `CI_RENDER_API_KEY`
- [x] The diff holds no hook URL, key or other secret value (only the test's fake `HOOKSECRET`/`KEYSECRET`)
- [x] Roadmap: 9.5 ✅

After you merge (checked on 26 Dec, after PR #35; ticked in step 10.3's commit):
- [x] The pull request's run skipped `deploy`; the run on `main` (`2de3df7`) deployed both services (API: build, update, live; site: live) and the health check answered `200`
- [x] The live API limits logins: 11 plain logins gave ten `401`s, then `429` with `retry-after: 59` (9.4 is live)
- [x] The IP check from 9.4: 11 logins, each with a different fake `X-Forwarded-For`, gave `429` on the 11th, so the last entry is the one Render adds
- [x] `/ui-check` on the live site (read-only): every open page clean, only the expected `404` on `/recipes/999999`. It found the step-number bug fixed in 10.3
- [ ] 9.3's open check: the 27 Dec 06:00 "Import recipes" run on n8n Cloud succeeded
