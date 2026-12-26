# Step 9.5: Deploy from CI: requirements

## Context
Since 9.2, Render's auto-deploy is off, so a merge to `main` changes nothing live until someone clicks Manual Deploy. 9.4 is merged but not live for exactly that reason: on 26 Dec the live API answered `401` to 11 logins in a row and never `429`. This step makes GitHub Actions deploy every merge to `main`, after the tests pass, as `tech-stack.md`'s "Deployment" section describes.

## Scope in
- **`.github/workflows/ci.yml`** gets a `deploy` job:
  - runs only on a push to `main` (a merge), after the `backend` and `frontend` jobs pass (`needs:`). Pull requests still only test.
  - runs `.github/scripts/deploy.sh` with the three secrets and the commit being deployed (`github.sha`)
  - `timeout-minutes: 30`
  - the workflow's `concurrency` cancels older runs only for pull requests. On `main` a new run waits, so a deploy is never cut off halfway.
- **`.github/scripts/deploy.sh`** (bash, `curl` and `jq`, both on GitHub's machines):
  1. calls the API's and the site's deploy hooks with `&ref=<commit>`, so Render deploys exactly the commit that was tested, not whatever `main` is by then
  2. reads each new deploy's id from the hook's `200` answer. A `202` (another deploy already running, no id to follow) or any other status fails, with a message.
  3. polls `GET https://api.render.com/v1/services/<srv-id>/deploys/<deploy-id>` every 15 s with the API key, up to 20 minutes. `live` is done. `build_failed`, `update_failed`, `pre_deploy_failed`, `canceled` and `deactivated` fail. The service id is read from the hook URL (`srv-...`), so no extra secret is needed.
  4. calls `GET <API>/api/health` with `Accept: application/json` every 10 s, up to 5 minutes, until it answers `200`
  - It prints each status, never a hook URL or the key. GitHub also masks secret values in logs.
- **A test for the script**, `.github/scripts/deploy_test.sh`: it puts a fake `curl` first on `PATH` that returns canned answers, and checks the exit code and output for: both deploys live and health `200` (passes); a `build_failed` (fails); a `202` from a hook (fails); health never `200` (fails). Poll waits are set to 0 through environment variables. It runs in a new `scripts` CI job with `shellcheck`, on every pull request.
- **Secrets you set** with `gh secret set` (table below). `gh secret list` shows their names, never their values.
- **Docs:** README "Deploy to Render" (CI deploys; the secrets; Manual Deploy only as a fallback); `tech-stack.md` "Deployment" (the read-only key, the `ref`, the timeouts). Roadmap ✅.

## Scope out
- Deploying only what changed (you chose: always both)
- Terraform in CI; Terraform stays manual on the Mac
- Rollback on a failed deploy. Render keeps the last live version running when a deploy fails, which is enough.
- Preview deploys for pull requests

## Decisions
- **You chose:** CI deploys 9.4 with its first run (no Manual Deploy now); a new read-only Render API key; both services on every merge.
- **The read-only key:** Render's scoped API keys belong to one workspace and get permissions per resource. CI's key gets only Deploys → "Deployment information: Read", which is enough for "Retrieve deploy". Starting a deploy needs no key, because the deploy hook URL is its own secret.
- **The deploy job sits in `ci.yml`,** not a separate workflow, so `needs:` ties it to the tests in the same run. That's the pattern from Render's own docs.
- **`deploy.sh` is a script, not inline YAML,** so it can be tested and run with `shellcheck`.
- **The first real run is the merge of this step.** It deploys 9.4 and 9.5 together. Right after it, the checks carried over from 9.4 run against the live API (`validation.md`).

## Secrets you set

| Secret (GitHub Actions) | How to make or find it |
|---|---|
| `RENDER_API_DEPLOY_HOOK` | Render → the API service → Settings → Deploy Hook → copy |
| `RENDER_SITE_DEPLOY_HOOK` | Render → the static site → Settings → Deploy Hook → copy |
| `CI_RENDER_API_KEY` | Render → Account Settings → API Keys → new key for this workspace, name `github-actions`, permissions "Clear all", then only Deploys → "Deployment information: Read" |

In your own terminal (not with `!` here), from the repository folder: `gh secret set RENDER_API_DEPLOY_HOOK --repo StringMeUp/recipe-box`, then the other two. Each one asks you to paste the value, without showing it.
