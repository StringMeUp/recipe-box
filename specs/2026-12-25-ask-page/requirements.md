# Step 8.4: Ask API and page: requirements

## Context
Step 8.3 built n8n's "Ask agent": it answers `{answer, recipe_ids}` from a hybrid search. This step lets a logged-in user ask from the app: `POST /api/ask` calls the agent and returns the answer with its recipes, and falls back to the backend's own keyword search when n8n or Claude fails, is asleep or is too slow (Principle 3). It's the last step of Phase 8.

## Scope in
- **`POST /api/ask`** (login), as in `tech-stack.md`:
  - body `{question}`, trimmed, 3–300 characters, otherwise `422`; `401` without a login
  - calls `POST {N8N_URL}/webhook/ask` with `X-Webhook-Secret: ASK_WEBHOOK_SECRET`, body `{question}`, timeout 30 s
  - n8n's answer must be `{"answer": "<non-empty text>", "recipe_ids": [<integers>]}`. The backend loads those recipes in that order, leaving out ids that no longer exist, and returns `200 {"answer": "...", "sources": [recipes]}`, each recipe in the usual shape (`is_mine` and `is_favorite` for the user).
  - **fallback**, `answer: null`: when `N8N_URL` is empty, or n8n can't be reached, times out, answers non-2xx, or in any other shape. `sources` is then at most 5 recipes matching any word of the question, best `ts_rank` first (an empty list when no word matches). A failure is logged as a warning; the user never sees a `5xx` because of n8n.
- **Backend code:** `ask()` on the existing n8n client (returns the parsed answer or `None`, never raises), `services/ask.py` (the rules: agent answer or fallback, loading recipes by id), `routers/ask.py` (thin), `schemas/ask.py`, setting `ASK_WEBHOOK_SECRET` (default empty).
- **The Ask page** `/ask`, behind the login like "My recipes", with an "Ask" link in the header for logged-in users:
  - a question box (3–300 characters, checked before sending) and an "Ask" button; a loading state while waiting ("Thinking…", button disabled), since it can take several seconds
  - the answer as text, with `**` and `__` removed, and each `[n]` turned into a link to the n-th recipe (a number without a recipe stays plain text)
  - the recipes as a numbered list of cards (1–5), so `[n]` matches. Heading: **"Sources"** when the answer cites at least one `[n]`; **"Closest recipes"** when it cites none; **"Recipes matching your words"** with a note that the AI answer isn't available right now when `answer` is null. Nothing found at all: a clear empty message.
  - an API error (such as `422` or no connection) is shown in place, like the other pages
- **`services/api.js`:** `ask(question)`.
- **Tests:**
  - pytest with a fake n8n client: an answer with sources in n8n's order; a deleted id left out; no match (`recipe_ids: []`, sources empty); n8n failing, timing out or answering another shape → `answer: null` and keyword sources ranked by `ts_rank`; any word matches; `N8N_URL` empty; `401`; `422` for too short and too long
  - the real client's `ask()` through `httpx.MockTransport`: URL, header, body, timeout; `None` for a connection error, a timeout, a `500`, non-JSON and a wrong shape; no request with `N8N_URL` empty
  - Vitest: loading state, an answer with linked citations and "Sources", no citation → "Closest recipes", `answer: null` → "Recipes matching your words" and the note, `**` stripped, an error message, and the length check before sending
- **README:** the Ask page in the status line and features, and how to try it locally; **`tech-stack.md`:** the label rule in the `POST /api/ask` details.

## Scope out
- Asking without a login, chat history and follow-up questions
- Streaming the answer
- Ask on the live site (9.2)

## Decisions
- **The user chose:** the list label comes from the citations ("Sources" with at least one `[n]`, otherwise "Closest recipes"; "Recipes matching your words" in the fallback), so the API stays as in `tech-stack.md`. Citations link to their recipes. The page strips `**` and `__`; the workflow is unchanged. A "no match" answer with recipes from the search shows them as "Closest recipes" (decided after 8.3).
- **The fallback reuses the 8.3 keyword rule** (`plainto_tsquery` with `&` turned into `|`), so "any word" means the same in n8n and the backend. It's one SQLAlchemy expression in `services/ask.py`, separate from `GET /api/recipes?q=`, which keeps `websearch_to_tsquery` (all words).
- **The n8n client gets a second method instead of a new class:** the same fake in `conftest.py` grows an `ask` that returns what a test sets, so no test can call n8n. In Kotlin terms: one interface, two methods, one fake.
- **The shape check is a Pydantic model** for n8n's answer: wrong types, a missing field or an empty answer all count as "another shape" and give the fallback.
- **The request runs in FastAPI's thread pool** (a plain `def` endpoint, like the others), so a 30-second wait doesn't block other requests.
- *Found during the build:* Pydantic's `strict=True` on a `list[int]` field doesn't make the items strict, so `"7"` was quietly turned into 7. A test caught it; the ids are now `list[StrictInt]`.
- *Found during the build:* the ask service needs recipes in the API's shape, which only `services/recipes.py` built (with private helpers). It now has one public `to_out_list()`, used by both the list and "Ask", so the shape is built in one place.
- *Found during the build:* the page's two helpers (`answerParts`, `listTitle`) live in `components/askAnswer.js`, not in `Ask.jsx`: the linter warns when a page file exports anything but its component (Vite's hot reload needs that), the same reason `useAuth.js` is its own file.
- The spec folder uses today's date (25 Dec), the day it was written.
