# Step 8.3: n8n workflow "Ask agent": requirements

## Context
Step 8.2 gave every recipe a vector. This step builds the n8n workflow that answers a question: it embeds the question, finds recipes by meaning and by words (hybrid search), and lets Claude write a short answer from them, citing them as `[1]`, `[2]`, …. Step 8.4 then calls it from `POST /api/ask` and the Ask page.

## Scope in
- **`n8n/ask-agent.json`** ("Ask agent"), as in `tech-stack.md`:
  - `POST /webhook/ask` with body `{question}`. `403` unless `X-Webhook-Secret` equals `ASK_WEBHOOK_SECRET`.
  - "Embed question": `POST {BACKEND_URL}/api/embeddings`, `"kind": "query"`, with the ingest key.
  - "AI Agent" with the "Anthropic Chat Model" (credential `Anthropic`, model `claude-haiku-5-5`), at most 3 iterations, "Return intermediate steps" on, and the tool call forced on the first turn.
  - The tool `search_recipes`: a Postgres tool (credential `Recipe Box DB (n8n_rag)`) with one fixed hybrid query. Its two query parameters, the question's vector and text, come from the earlier nodes. The model passes nothing.
  - "Build answer" (Code): `answer` from the agent's text, `recipe_ids` from the last `search_recipes` result in the intermediate steps, in rank order. Then "Respond" with `200 {answer, recipe_ids}`.
- **The hybrid query** (vector part: cosine similarity ≥ a minimum, best 20; keyword part: `plainto_tsquery` with `&` turned into `|`, best 20 by `ts_rank`; merged by Reciprocal Rank Fusion with k = 60; top 5, numbered 1–5, with id, title, description, ingredients, cooking time and tags).
- **Test questions and the comparison** in `backend/scripts/`:
  - `eval_recipes.json`: a snapshot of the 52 local (TheMealDB) recipes plus about 6 short hand-written ones (such as a no-bake cheesecake), so some questions match only by meaning.
  - `eval_questions.json`: about 10 questions, each with the recipe titles it should find. One question has no match.
  - `compare_search.py`: loads the set into `recipes_test` in one transaction, embeds it with the local model, runs keyword-only, vector-only and hybrid search for each question, prints hits in the top 5 and the rank of the first expected recipe, and rolls back. The hybrid SQL is read from `n8n/ask-agent.json`, so the script and the workflow can't drift apart.
  - The similarity minimum is set from its output (it starts at 0.5).
- **Tests** (pytest, no n8n, no network, no model): `tests/test_hybrid_search.py` runs the query from `n8n/ask-agent.json` on `recipes_test` as `n8n_rag`, with small hand-made vectors. It checks that a keyword-only match and a vector-only match both come back, that a recipe found by both ranks first, that a recipe below the minimum or without an embedding and with no word in common is left out, that there are at most 5 rows numbered 1–5, and that a question with no match gives no rows.
- **`docker-compose.yml`:** n8n gets `ASK_WEBHOOK_SECRET`.
- **`tech-stack.md`:** the model becomes `claude-haiku-5-5`; the chosen minimum and the forced first tool call are written down.
- **README:** the "Ask agent" section (credential, import, publish, try it with `curl`) and the comparison's result.

## Scope out
- `POST /api/ask`, the keyword fallback and the Ask page (8.4)
- The workflow and credentials on Render (9.2)
- Chat memory or follow-up questions

## Decisions
- **The user chose:** Claude Haiku 5.5 instead of Opus 5.5 (about $0.0004 a question instead of $0.016, and faster against 8.4's 30-second timeout). **The user builds the workflow by hand** in the n8n editor from Claude's step-by-step instructions, so they can explain each node. Claude then checks it, runs it and exports it. The `Anthropic` credential was created by the user; its name must be exactly `Anthropic`.
- **The comparison stays** (it's in the roadmap): it sets the similarity minimum from data instead of a guess and shows whether hybrid beats each half alone.
- **The query lives only in the workflow.** The test and the script read it from `n8n/ask-agent.json`, so one SQL text is tested, compared and run.
- **The model chooses nothing in the query.** In Kotlin terms: the tool is a function with no parameters whose arguments are bound beforehand, so the model can only decide *whether* to call it.
- **`recipe_ids` come from the tool's result,** never from the model's text, so a made-up id can't appear.
- **Forced first tool call** (an AI Agent option): small models sometimes answer without searching. With it on, every answer is built on a search.
- **TheMealDB snapshot in the repo:** TheMealDB allows its test key "for educational use"; the snapshot is small and only used for evaluation.
- *Changed during the build:* the user asked Claude to build the workflow after all. Claude built it through n8n's MCP server (validated SDK code, then created, published and exported), and the user reviews it in the editor. The click-by-click guide wasn't needed.
- *Found during the build:* the similarity minimum is **0.55**. The off-topic question's best recipe scored 0.524, and every cooking question's best scored above 0.61; Nomic's similarities sit in a narrow band (about 0.45–0.76), so the margin is small and may need another look when the collection grows. On the test set, hybrid finds 14 of 18 expected recipes, the same as vector-only, and keyword-only finds 13. Hybrid isn't better than vector-only here; the README says so.
- *Found during the build:* when the search returns recipes but none fits (such as "vegetarian dinner with lentils" over the live recipes), the agent says it found no matching recipe, yet `recipe_ids` still lists the 5 search results. It follows the contract (`recipe_ids` are the search's, in `[n]` order), but 8.4 would show 5 sources under "no match". Left for the user to decide in 8.4.
- *Found during the build:* SQLAlchemy doesn't see `:p1` as a parameter when `::vector` follows it, so the test and the script write `(:p1)`. n8n refuses a node group that holds a trigger or a branch, so only "Answer the question" is grouped.
- The spec folder uses today's date (25 Dec), the day it was written.
