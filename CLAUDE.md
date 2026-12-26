# CLAUDE.md

Before any work, read `specs/mission.md`, `specs/tech-stack.md` and `specs/roadmap.md`. They are the source of truth. If something there is wrong or impossible, say so and stop. Don't work around it silently.

## Workflow for a step
The roadmap follows the course's 10 phases. Each phase is split into steps numbered `<phase>.<step>`, such as 4.2. Each step has its own spec, branch and pull request, and never covers two phases.

1. Take the next step in `specs/roadmap.md` without a ✅ and branch from an up-to-date `main`: `feature/phase-<N>-<M>-<short-name>`, for example `feature/phase-4-1-recipes-api`.
2. **Ask the user** about anything the constitution leaves open. Then write `specs/YYYY-MM-DD-<short-name>/` with `requirements.md` (context, scope in and out, decisions), `plan.md` (numbered task groups, built in order; no commit per group, tests go with the code they test) and `validation.md` (checks Claude runs before handing over; no box for CI, whose result shows on the pull request). Keep them short.
3. **Stop for review.** Hand the spec over uncommitted. Write code only after the user approves.
4. Build it group by group from `plan.md`. A step has exactly one commit: the spec folder, the code, its tests, the README, the ticked `validation.md` and the roadmap ✅ together. A second commit only if extremely necessary, and the hand-over says why.
5. Run every check in `validation.md` and report failures as they are. When the step touches `frontend/` or `backend/`, run `/ui-check` (Playwright MCP, step 6.2) as one of those checks and put its result in the hand-over.
6. Add a short step note to the Obsidian vault (`docs/vault/Steps/`, through the `obsidian` MCP tools) and link it from `Home.md`. Add ✅ to the step heading in the roadmap, and to the phase heading when it was the phase's last step, in the step's one commit. Commit, and hand over: what was built, how to try it, and the two or three parts most worth reading.

## Rules
- Never push, open pull requests, or run `terraform apply` or `terraform destroy`. The user does that.
- Commit in the user's name (the git config author) and never add a `Co-Authored-By` line or any other AI attribution to a commit. Each commit has a short subject line and a one- or two-sentence description. A pull request description drafted by `/pr-draft` keeps its Claude Code line.
- Never read, print or commit `.env`, `*.tfvars` or Terraform state. `.env.example` shows the variable names. Exported n8n workflows hold no secrets: the Claude key and the database password live only in n8n credentials.
- Never ask for an API key, password or connection string in the chat. If the user pastes one, tell them to rotate it.
- Each commit leaves the project working: code, its tests and its README change go in the same commit.
- Anything left over from an earlier step, such as a tick or a small fix, goes into the next step's commit, never into a commit of its own.
- Only the current step. No extra features or abstractions.
- The API in `specs/tech-stack.md` is the contract. From step 6.1 on, the n8n workflows in `n8n/` and the MCP server follow it, and the backend doesn't change it to suit them.
- n8n reads and writes the database only as the `n8n_rag` role, with fixed, parameterized queries. Never SQL written by a model.
- Prefer the simplest thing that meets the spec.
- Add or update tests for changed behavior. A test must be able to fail for a real bug.
- Update `README.md` when how-to-run changes.

## About the user
Strong in Kotlin and Android, new to Python, React and Terraform. Reviews the code but doesn't write it. The user must be able to explain every part to the professor. Explain with a short Kotlin or Compose comparison where it helps.

## Local environment
These commands work once the step in brackets is done.
- `docker compose up -d --wait` (1.2): Postgres on `localhost:5432` (`app` / `app`, database `recipes`) and n8n on `localhost:5678`
- Backend (1.3): in `backend/` with `.venv` active, `alembic upgrade head`, then `uvicorn app.main:app --reload`, port 8000
- Frontend (1.4): in `frontend/`, `npm run dev`, port 5173
