# Final check against "Requirements and Grading"

Checked on Sat 26 Dec 2026 against the live app (https://recipe-box-sam.onrender.com, API https://recipe-box-api-ahnr.onrender.com) and `main` at `285c486`. **Result: no gaps.** One README problem found and fixed in this step (marked *fixed*).

## Before you start
| Requirement | Evidence | Result |
|---|---|---|
| GitHub repository, `ibecir` a collaborator | `gh api repos/StringMeUp/recipe-box/collaborators` lists `ibecir` | ok |
| GitHub Student Pack | The user's own account, not visible from the repository | not checkable here |
| Constitution and agent rules | `specs/mission.md`, `specs/tech-stack.md`, `specs/roadmap.md`, `CLAUDE.md` (PR #1) | ok |

## Technology
| Part | Evidence | Result |
|---|---|---|
| Backend | Python 3.13 + FastAPI, `backend/` | ok |
| Frontend: React | React 19 + Vite, `frontend/` | ok |
| Database: PostgreSQL | PostgreSQL 17 + pgvector, locally (Docker) and on Render | ok |
| Unit tests in CI on every PR | `.github/workflows/ci.yml`; PR #36–#38 checks green | ok |
| Automation: n8n | Three workflows on n8n Cloud, exports in `n8n/` | ok |
| Deployment with Terraform | `infra/*.tf` (Render provider) | ok |

## Minimum requirements
| Area | Evidence | Result |
|---|---|---|
| ≥ 5 own tables, 1:n and n:m, migrations | `users`, `recipes`, `tags`, `recipe_tags`, `favorites` (embeddings are a column, not a table); users 1:n recipes, recipes n:m tags, users n:m recipes (favorites); migrations `0001`–`0005` in `backend/alembic/versions/` | ok |
| Register, log in, log out; hashed passwords; protected endpoints and pages | Live: register `201`, login `200`, create without token `401`; Argon2 (`pwdlib`); `RequireAuth` guards `/recipes/new`, `/my-recipes`, `/favorites`, `/ask`; logout tried in the UI check | ok |
| CRUD from the React UI through the API to PostgreSQL, validated | Live API: create `201`, invalid body `422`, update `200`, delete `204` then `404`, imported recipe `403`; form errors in the UI (`RecipeForm.test.jsx`); UI check locally | ok |
| ≥ 10 merged PRs, ≥ 1 per phase | 37 merged PRs (#1–#38 except #3), branches `feature/phase-<N>-…` for every phase 1–10 | ok |
| Backend tests for every phase, passing in CI | 23 backend test files (303 tests, all passing in a fresh clone); CI green on `main` (`backend`, `frontend`, `scripts`, `deploy`) | ok |
| ≥ 1 n8n workflow connected to the app | "Import recipes" (schedule + webhook → `POST /api/recipes/import`), "Embed recipes", "Ask agent", all active on n8n Cloud | ok |
| MCP server, ≥ 3 tools, one a write, shown from an agent | `search_recipes`, `get_recipe`, `add_recipe` (write); `recipe-box-live` search from Claude Code returned 4 matches on 26 Dec; `add_recipe` live check in 9.6 | ok |
| RAG "ask" with sources | Live `POST /api/ask` and the live Ask page: an answer citing `[1]` with a "Sources" list (hybrid vector + full-text search) | ok |
| Live URL, Terraform, no secret in git, CI tests every PR, deploys every merge, health check | Site and API answer `200`; `gitleaks git` over 100 commits found 2 matches, both the local example key `local-…` from `.env.example` in README curl examples (false positives); no `.env`, `*.tfvars` or state tracked; the `deploy` job calls `/api/health` | ok |
| README: live URL, run locally, tests, connect the MCP server | README "For the professor", "Run it locally", "Tests", "MCP server", "Remote MCP server"; quick start followed in a fresh clone | ok |

## Phases (done when)
| # | Phase (course numbering) | Evidence | Result |
|---|---|---|---|
| 1 | Constitution and skeleton | PRs #1–#8; `/api/health` | ok |
| 2 | Database schema | PRs #9–#10; migrations seed the five tags; `test_schema.py`, `test_tags.py` | ok |
| 3 | Authentication | PRs #11–#12; `test_auth.py`, `Login.test.jsx`, `RequireAuth.test.jsx` | ok |
| 4 | Core backend | PRs #13–#14; `test_recipes.py`, `test_recipe_filters.py`, `test_favorites.py` | ok |
| 5 | Core frontend | Roadmap Phase 6 (order swapped, explained in `specs/roadmap.md`): PRs #18–#20 | ok |
| 6 | Automation (n8n) | Roadmap Phase 5: PRs #15–#17; export `n8n/import-recipes.json` | ok |
| 7 | MCP server | PR #22; remote in PR #37 | ok |
| 8 | RAG | PRs #23–#27 | ok |
| 9 | Deployment and CI/CD | PRs #31–#35, #37 | ok |
| 10 | Final polish | PRs #28–#29, #36, #38 and this step | ok |

## Grading parts
| Part | Where it is shown | Result |
|---|---|---|
| SDD process (4) | One spec folder per step in `specs/`, one branch and PR per step, commits spread over 23–26 Dec | ok |
| Database and core features (6) | See minimum requirements above; UI check desktop and phone, local and live | ok |
| Unit tests (2) | 303 backend + 83 frontend tests; CI green | ok |
| Automation (2) | Three active workflows; the live Ask answer and imported recipes prove they run | ok |
| MCP server (3) | Three tools, one a write; local and remote | ok |
| RAG (3) | Live Ask with sources | ok |
| Deployment and CI/CD (3) | Terraform, secret scan, `deploy` job with health check, live URLs | ok |
| Documentation (2) | README checked by following it in a fresh clone | ok, *fixed:* the README now says that a second clone shares the first one's Docker data (fixed project name) and how to use `-p` |

## Open items
- 9.3's first scheduled 06:00 run on n8n Cloud is on 27 Dec. The import works when run by hand and by webhook (9.3). The 06:00 run is checked if the commit is made after it.
- The n8n MCP server can't list executions because the workflows have MCP access off. That is fine for grading; the demo shows the executions list in n8n Cloud itself.
