# Step 9.2: First deployment on Render: plan

The step has one commit for everything below.

1. **Terraform files**
   - `infra/` as in `requirements.md`; `terraform fmt` and `terraform validate`; `.terraform.lock.hcl` committed, state and `.terraform/` ignored (already in `.gitignore`).

2. **README**
   - "Deploy to Render": install Terraform, export the two variables, `terraform init`, `terraform apply -target=render_postgres.db`, the role check (run with `psql` from the Postgres container, the URL read from `terraform output` inside the command so it's never shown), then `terraform apply`.
   - "Live app": the two live URLs; the "Ask" note (keyword results until 9.3).

3. **First apply (the user)**
   - Database alone, the role check (stop here if it fails), then the full apply. Claude watches the Render deploy logs only through what the user pastes or the dashboard shows, never the state.

4. **Live check and commit**
   - Run `validation.md` against the live URLs, `/ui-check` on the live site; tick; ✅ on 9.2 in the roadmap.
   - Commit: "Deploy to Render with Terraform"
