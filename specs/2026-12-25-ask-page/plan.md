# Step 8.4: Ask API and page: plan

The step has one commit for everything below.

1. **n8n client, with tests**
   - `config.py`: `ask_webhook_secret` (default empty).
   - `services/n8n.py`: `ask(question)` with the 30-second timeout and the shape check; returns the answer or `None`, logs failures.
   - `tests/conftest.py`: the fake gets `ask`; `tests/test_n8n_ask.py`: the real client through `httpx.MockTransport`.

2. **`POST /api/ask`, with tests**
   - `schemas/ask.py`, `services/ask.py` (agent answer, recipes by id in order, keyword fallback), `routers/ask.py`, router added in `main.py`.
   - `tests/test_ask.py`: the cases in `requirements.md`.
   - Check that tests can fail: the order of `recipe_ids` ignored, the fallback using all words, an n8n error let through.

3. **The Ask page, with tests**
   - `services/api.js`: `ask()`. `pages/Ask.jsx` (form, loading, answer with linked citations, numbered cards, the three labels, empty and error states); the route in `App.jsx` behind `RequireAuth`; the "Ask" link in `Header.jsx`.
   - `pages/Ask.test.jsx`: the cases in `requirements.md`.

4. **Docs and checks**
   - `tech-stack.md`: the label rule. README: status, features, trying "Ask" locally.
   - Run `validation.md`; tick what passes; ✅ on 8.4 and on Phase 8 in the roadmap.
   - Commit: "Add the Ask API and page"
