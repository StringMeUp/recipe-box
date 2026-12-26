# Secrets in tfvars after the rotation

26 Dec, step 10.6.

Until the rotation, Terraform generated the app's secrets with `random_password` and kept them only in its state. After the user rotated them by hand, Terraform would have put the old ones back, and because the new database user had a new name, it would also have replaced the database.

**Decision:** the four secrets the API uses are Terraform variables, set in the git-ignored `infra/terraform.tfvars` and backed up in the password manager, and the database ignores `database_user`. Terraform still knows the real values, so `plan` stays clean and `output` works. `IMPORT_WEBHOOK_SECRET` left Terraform, because only n8n checks it.

**Rejected:** telling Terraform to ignore the secrets (`ignore_changes` on `env_vars`). Its records would then show old values that no longer work.

[[Home]] · [[10.6 Terraform after the key rotation]]
