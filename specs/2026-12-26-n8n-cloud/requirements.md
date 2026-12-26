# Step 9.3: Workflows on n8n Cloud: requirements

## Context
Since 9.2 the app is live on Render, but n8n runs only on the Mac, so the live site has no daily import and "Ask" shows keyword results without an answer. This step moves the three workflows to n8n Cloud. n8n Cloud doesn't let nodes read `$env`, so the workflows stop using it: the backend address is written into them, and the ingest key and webhook secrets move into n8n credentials. The local n8n keeps working the same way.

## Scope in
- **The three workflows** (`n8n/*.json`), changed in the local n8n and exported again:
  - **Webhooks:** each Webhook node uses its own header authentication (`Header Auth`) with the credentials `Import webhook secret`, `Embed webhook secret` and `Ask webhook secret` (header `X-Webhook-Secret`). The `Secret matches?` If nodes and their `Answer 403` nodes are removed, because n8n now refuses a wrong secret itself.
  - **Backend calls:** each workflow calls the backend from one HTTP node (`Send to backend`, `Get vectors`, `Embed question`). Each one gets:
    - the live address `https://recipe-box-api-ahnr.onrender.com` written in
    - `X-API-Key` from the Header Auth credential `Recipe Box ingest key`, replacing the header typed in the node
    - for the sleeping free API: *Retry on fail* (3 tries, 5 s apart: found in the build that n8n caps the wait at 5 s, not 10 s as first planned), a 120 s timeout and the header `Accept: application/json` (found in the build: with n8n's default Accept, which includes `text/html`, Render answers a sleeping API with an instant `503` "Application loading" page; with JSON only, it held the request 35 s until the API woke)
  - No `$env` anywhere in the files. Everything else, including the queries, the Code nodes and the 06:00 Europe/Sarajevo schedule, stays as it is.
- **Locally:** `docker-compose.yml` drops `N8N_BLOCK_ENV_ACCESS_IN_NODE`, `BACKEND_URL`, `INGEST_API_KEY` and the three webhook secrets from the n8n service. You create the four Header Auth credentials in the local n8n by hand, with the values from `.env`. After importing a workflow, you change its one backend URL to `http://host.docker.internal:8000` (a README step). `.env.example` drops `BACKEND_URL`. The backend still reads `INGEST_API_KEY` and the secrets from `.env`.
- **Terraform** (`infra/main.tf`):
  - the API gets `N8N_URL` = the n8n Cloud address, written as a local in `main.tf` because it isn't secret
  - the database's allow list becomes your `db_allowed_cidrs` plus n8n Cloud's 26 published outbound ranges (docs.n8n.io/manage-cloud/cloud-ip), kept as a committed local list
- **Hardening `n8n_rag`** (`n8n/rag-role.sql`, so it applies locally and on Render): `ALTER ROLE n8n_rag CONNECTION LIMIT 5` and `ALTER ROLE n8n_rag SET statement_timeout = '10s'`. A test checks both in `pg_roles`.
- **The accepted risk, written down** in this file (below) and in `tech-stack.md`'s Access section.
- **`.mcp.json`:** `n8n-mcp` points at the cloud instance's MCP address. If it needs a token, the token comes from an environment variable and is never written in the file.
- **On Render and n8n Cloud (you do these, following the README):**
  1. `terraform apply`
  2. `n8n/rag-role.sql` with `psql` against the external database URL, then `\password n8n_rag`
  3. the credentials in n8n Cloud
  4. import the three workflows, pick the credentials and publish them
- **Test** (`backend/tests/test_workflows.py`), reading the three files: no `$env`; every Webhook node uses Header Auth with its credential; every backend HTTP node uses `Recipe Box ingest key`, has no `X-API-Key` typed in, and retries.
- **README:** "Deploy to Render" gets an "n8n Cloud" part with the steps above. The local n8n sections describe the credentials and the URL edit. The live "Ask" note is updated.

## Scope out
- Deploys from CI (9.4); the remote MCP server (9.5)
- Copying local recipes to Render. The live list fills from the daily import, from the import webhook called a few times by hand, and from users.
- Any change to the backend's API or its timeouts (30 s for Ask, 5 s for the embed call).

## Decisions
- **The user chose:** they create the local credentials by hand, the same way as on Cloud. The exported files hold the live address. Locally that one field is changed after importing, because production doesn't depend on the local setup. The n8n Cloud address goes into `main.tf` once the trial instance exists (it doesn't yet).
- **Accepted security risk: the database is reachable from all of n8n Cloud.** The user chose this on 26 Dec (Option A) over moving n8n's database access behind the API (Option B).
  - **What's exposed:** the 26 ranges are shared by every n8n Cloud customer. So anyone running n8n Cloud reaches the database's login prompt, and only `n8n_rag`'s password and TLS stop them.
  - **Why it's accepted:**
    - `n8n_rag` can read only recipes and tags, which are public through the API anyway, and write only `embedding`. It can't see users or password hashes, and it can't insert or delete.
    - At worst, a stolen login spoils embeddings, which the next run of "Embed recipes" can repair.
    - n8n's own docs recommend an allow list plus authentication.
    - The live app only needs to last about a month, for the course.
  - **What limits it:**
    - a random password of at least 32 characters
    - SSL required in the credential
    - `CONNECTION LIMIT 5`, so the free database's connections can't be used up through the role
    - `statement_timeout` of 10 s, so a runaway query can't tie up the database
  - **What would change it:** Option B. n8n would reach the data only through new API endpoints with the ingest key (pending embeddings, save an embedding, hybrid search). `n8n_rag` would go away, and the allow list would go back to your IP only. That needs a re-plan of Principle 1, so it was left out for time.
- **n8n Cloud's ranges go in `main.tf`, not `terraform.tfvars`:** the ranges are public, and committing them makes them reviewable. The docs say they rarely change; if n8n starts being refused, compare the list with the page.
- **The address is written into the one backend HTTP node of each workflow,** with no separate settings node: there is only one such node per workflow.
- **Header Auth on the Webhook node replaces the If check.** The status n8n returns for a wrong secret isn't in its docs, so the build checks it with `curl` against the local n8n. If it's `401` rather than `403`, `tech-stack.md` says so. The backend treats any non-2xx answer as a failure either way.
- **Retries for the sleeping API:** Render holds a request while a free service wakes up (about a minute), but only one that asks for JSON: a request that also accepts HTML gets the loading page at once, so the backend node sends `Accept: application/json`. The 120 s timeout covers that, and the retries cover a dropped connection. The Ask webhook's call to `/api/embeddings` comes from the backend's own request, so the API is already awake by then.
- `tech-stack.md` "For all workflows" and "Environment variables" are rewritten from `$env` to credentials.

## Secrets you set

| Secret | Where it goes | How to make or find it |
|---|---|---|
| `n8n_rag` password | Render database (`psql` `\password n8n_rag`), then the n8n Cloud credential `Recipe Box DB (n8n_rag)` | Generate a random one of at least 32 characters in your password manager |
| Claude API key | n8n Cloud credential `Anthropic` | platform.claude.com → API keys (a new key for Cloud, so the local one can be revoked on its own) |
| Database host and name | n8n Cloud credential `Recipe Box DB (n8n_rag)`, SSL on | Render dashboard → `recipe-box-db` → Connections → External (host name only; the user is `n8n_rag`) |
| `Recipe Box ingest key` | n8n Cloud Header Auth credential, name `X-API-Key` | `terraform -chdir=infra output -raw ingest_api_key` |
| `Import`, `Embed` and `Ask webhook secret` | three n8n Cloud Header Auth credentials, name `X-Webhook-Secret` | `terraform -chdir=infra output -raw import_webhook_secret` (and `embed_…`, `ask_…`) |
| The same four, locally | local n8n Header Auth credentials | `INGEST_API_KEY`, `IMPORT_WEBHOOK_SECRET`, `EMBED_WEBHOOK_SECRET`, `ASK_WEBHOOK_SECRET` in your `.env` |
| n8n MCP token (only if Cloud needs one) | an environment variable in your shell, read by `.mcp.json` | n8n Cloud → Settings → MCP |

Claude never runs `terraform output`, reads `.env` or sees any of these.
