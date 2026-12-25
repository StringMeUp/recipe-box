# Step 8.3: n8n workflow "Ask agent": plan

The step has one commit for everything below.

1. **The hybrid query, with tests**
   - Write the query (parameters `$1` = vector as text, `$2` = question).
   - `tests/test_hybrid_search.py`: the cases in `requirements.md`, reading the query from `n8n/ask-agent.json` (a minimal JSON with just the query until the real export replaces it).
   - Check that a test can fail: the `|` rewrite left out, the minimum left out, `LIMIT 5` removed.

2. **Test set and comparison**
   - `backend/scripts/eval_recipes.json` (snapshot plus hand-written ones), `eval_questions.json`, `compare_search.py`.
   - Run it, pick the minimum, and put it into the query.

3. **The workflow** (built by Claude through n8n's MCP server, at the user's request)
   - `docker-compose.yml`: `ASK_WEBHOOK_SECRET` for n8n; restart n8n.
   - Build, validate, create and publish it in the local n8n; run the test questions through the webhook; export it to `n8n/ask-agent.json` without ids or secrets.

4. **Docs and checks**
   - `tech-stack.md`: Haiku 5.5, the minimum, the forced first tool call.
   - README: status line, the "Ask agent" section, the comparison table.
   - Run `validation.md`; tick what passes; ✅ on 8.3 in the roadmap.
   - Commit: "Add the Ask agent workflow"
