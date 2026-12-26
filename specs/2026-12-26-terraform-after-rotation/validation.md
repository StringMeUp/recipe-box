# Step 10.6: Terraform after the key rotation: validation

Before the commit:
- [x] You: `terraform -chdir=infra init` updates the lock file without errors (the `random` provider left `.terraform.lock.hcl`)
- [x] You: `terraform -chdir=infra plan` shows no change to any resource ("No changes. Your infrastructure matches the configuration.")
- [x] `random_password` and `import_webhook_secret` appear nowhere in `infra/*.tf`
- [x] `terraform.tfvars.example` has the four names with `""` (checked by count, without printing the file's values)
- [x] `git status` lists no `.env`, `*.tfvars` or state file
- [x] Secret scan with `.gitleaks.toml`: `gitleaks git` on 101 commits and `gitleaks dir` on each of the 17 files in the commit, one per call: no leaks found. Without the config, only the two known false positives
- [x] The config still catches real secrets: a temporary file with two fake keys gave a finding (then deleted)
- [x] Live: login and Ask with "Sources" work (you checked after the rotation)
- [x] Roadmap 10.6 ✅; vault note linked from `Home.md`; every `[[link]]` resolves
