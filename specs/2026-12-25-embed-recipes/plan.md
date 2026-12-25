# Step 8.2: n8n workflow "Embed recipes": plan

The step has one commit for everything below.

1. **Backend: clear and poke, with tests**
   - `config.py`: `n8n_url` and `embed_webhook_secret`, both default empty.
   - `backend/app/services/n8n.py`: the client with `start_embedding()`, and the `get_n8n` dependency.
   - `services/recipes.py`: `PUT` clears `embedding` and sets `updated_at = now()`.
   - `routers/recipes.py`: a background task after create, update and a new import.
   - `tests/conftest.py`: the fake n8n client for every test; `tests/test_embedding_refresh.py`: the cases in `requirements.md`.
   - Check that the important tests can fail: the clear left out, the call made for a duplicate import, an exception let through.

2. **The `n8n_rag` role, with tests**
   - `n8n/rag-role.sql`.
   - `tests/test_rag_role.py`: runs the script on `recipes_test` and checks what the role may and may not do.
   - Locally: run it on `recipes` with a generated password and import the matching credential into n8n (password never printed).

3. **The workflow**
   - Build "Embed recipes" in the local n8n through its MCP server; run it by hand until every recipe has an embedding.
   - Export it to `n8n/embed-recipes.json` without ids or secrets.
   - `docker-compose.yml`: `EMBED_WEBHOOK_SECRET` for n8n.

4. **Docs and checks**
   - `tech-stack.md`: the loop reworded (one read of up to 200, batches of 10), `updated_at::text`, the `202` answer, and `PUT` moving `updated_at`.
   - README: status line and the "Embed recipes" section.
   - Run `validation.md`; tick what passes; ✅ on 8.2 in the roadmap.
   - Commit: "Add the Embed recipes workflow"
