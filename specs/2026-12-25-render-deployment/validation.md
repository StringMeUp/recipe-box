# Step 9.2: First deployment on Render: validation

```bash
cd infra && terraform fmt -check && terraform validate
git diff --name-only main...HEAD
curl -s -o /dev/null -w "%{http_code}\n" https://<api>/api/health
```

- [x] `terraform fmt -check` and `terraform validate` pass
- [x] The diff has no state, `.tfvars`, `.terraform/` or secret value; `.terraform.lock.hcl` is committed
- [x] The role check on the Render database passed: `vector` created, a role created and dropped
- [x] `GET /api/health` on the live API answers `200`
- [x] The live site loads, shows the tags, and its requests go to the live API with no CORS error
- [x] On the live site: register, log in, write a recipe, see it in the list, edit it, delete it
- [x] Reloading `/recipes/<id>` on the live site shows the recipe, not a 404
- [x] "Ask" on the live site shows keyword results without an answer (no n8n yet)
- [x] `/ui-check` on the live site: no console errors or failed requests, desktop and phone screenshots
- [x] Backend and frontend tests still pass (no app code changed)

Run on 25 Dec against https://recipe-box-sam.onrender.com and https://recipe-box-api-ahnr.onrender.com (the API got a suffix from Render). Role check: `CREATE EXTENSION`, `CREATE ROLE`, `DROP ROLE`. Backend 265 and frontend 79 tests pass. `/ui-check` on the live site: register, log in, write, favorite, edit, reload, delete, My recipes, My favorites, Ask (keyword fallback) and the missing recipe page all work, at desktop and phone width; the only console error is the expected `404` for `/recipes/999999`. A `ui-check-…@example.com` user stays in the live database.

What came up during the step, all fixed in this commit:
- Render answered `not found: owner` for a `usr-` owner id; a workspace id (`tea-`) works. README and the secrets table say so.
- The API's first deploy started before the CORS env group was linked, so it ran without `CORS_ORIGINS` until one manual redeploy. README says so.
- The user moved the services into a Render project in the dashboard; the next plan wanted to remove them. `ignore_changes = [environment_id]` on all three; `terraform plan` then reports "No changes".
- The site was first created as `recipe-box` and got the address `recipe-box-5r4l`. It was replaced (`terraform apply -replace=render_static_site.web`) as `recipe-box-sam`, then the API redeployed for the new `CORS_ORIGINS`. Checked again on the new address: login, `me`, tags and recipes `200`, CORS allows only the new address, no console errors.
- The database was first open to any IP (`0.0.0.0/0`). The user didn't want that: it now allows only `db_allowed_cidrs`, set in the git-ignored `infra/terraform.tfvars` (the user's IP), with a validation that refuses an empty list or `0.0.0.0/0`. n8n Cloud's published addresses are added in 9.3.
