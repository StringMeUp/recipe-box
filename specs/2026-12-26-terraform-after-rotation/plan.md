# Step 10.6: Terraform after the key rotation: plan

The step has one commit for everything below.

1. **`infra/`:** the changes already made (main, variables, outputs, tfvars.example); remove `random` from `versions.tf`; you run `terraform -chdir=infra init` (updates `.terraform.lock.hcl`) and `terraform -chdir=infra plan` (must be "No changes").
2. **`.gitleaks.toml`** and the README line on how to run a scan.
3. **Docs:** README "Deploy to Render", "Rotating secrets", n8n Cloud step 3; `tech-stack.md`; roadmap 10.6 ✅; vault step note, "Changes to the plan", `Home.md`.
4. **Checks and commit:** `validation.md`; a secret scan of each file in the commit, one per call, and of the git history; commit "Take the secrets from tfvars after the key rotation".
