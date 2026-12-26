# Step 9.5: Deploy from CI: plan

The step has one commit for everything below.

1. **Script and its test**
   - `.github/scripts/deploy.sh` and `.github/scripts/deploy_test.sh`, as in `requirements.md`.
   - Run the test locally. `shellcheck` and `actionlint` aren't installed on the Mac, so I ask before `brew install shellcheck actionlint`; without them, the `scripts` job and GitHub check them on the pull request.
2. **Workflow**
   - `ci.yml`: the `scripts` job (shellcheck and the test), the `deploy` job, and `concurrency` that cancels only pull request runs.
3. **Secrets (you)**
   - The read-only Render key and the two deploy hooks, set with `gh secret set`. I check the names with `gh secret list`.
4. **Docs**
   - README "Deploy to Render", `tech-stack.md` "Deployment", roadmap ✅ on 9.5.
5. **Checks and commit**
   - `validation.md`. This step doesn't touch `frontend/` or `backend/`, so no `/ui-check` before the commit. It runs on the live site after the first CI deploy.
   - Commit: "Deploy every merge to main from CI"
