# Step 8.4: Ask API and page: validation

Run with `docker compose up -d --wait`, `.venv` active in `backend/`, and the backend, the frontend and the published "Ask agent" running for the live checks.

```bash
git diff --name-only main...HEAD
cd backend && pytest -v
cd ../frontend && npm test && npm run build
```

- [x] The diff lists only `specs/`, `README.md`, `backend/app/`, `backend/tests/` and `frontend/src/`
- [x] `pytest` passes, the new tests included, with no request to n8n
- [x] Each of these makes a test fail when broken on purpose (then put back): n8n's order ignored, the fallback using all words, an n8n error let through
- [x] `npm test` and `npm run build` pass, the new tests included
- [x] Live: a question gets an answer with linked `[n]` citations and "Sources"; a question with no fitting recipe shows "Closest recipes" or the empty message; the off-topic question gets no sources
- [x] Live, with n8n stopped: the same question answers within a second with "Recipes matching your words" and the note, and no error; after starting n8n, the answer is back
- [x] A visitor who opens `/ask` is sent to the login page
- [x] `/ui-check` runs clean at desktop and phone width, the Ask page included (asking, loading, answer, fallback)

`pytest`: 246 tests pass (28 new: 13 for the client's `ask()`, 15 for `POST /api/ask`), all with the fake n8n client or a fake transport. Breaking n8n's order, the any-word rule and the error handling made 1, 2 and 11 tests fail. `npm test`: 56 pass (10 new, plus the header's "Ask" link); `npm run build` and `npm run lint` are clean. Live, through the API with a throwaway user: "spicy curry with coconut milk" got an answer citing `[1]` and `[3]` with 5 sources in n8n's order; "vegetarian dinner with lentils" got "I found no matching recipe…" with 5 closest recipes; "how do I change a car tyre" got no sources; no login gave `401`. With n8n stopped, the same question answered `200` in 7 ms through the API (43 ms in the page) with `answer: null` and 5 keyword recipes; after starting n8n the AI answer was back. `/ui-check`: home, tag filter (10), search ("chicken": 8), "Load more" (12 → 24), a recipe page, `/recipes/999999`, login, register, new recipe, My recipes, My favorites, and Ask (the length check, "Thinking…", an answer with 3 citation links and "Sources", a citation opening its recipe, "Closest recipes", and the fallback with the note) at 1280×800 and 390×844, then log out. A visitor opening `/ask` was sent to `/login`. No console errors and nothing wider than the screen; the only non-2xx requests were the expected `404`s on `/recipes/999999`. One check line first said a citation opened the "Ask" heading: the script had read the heading before the page changed, and a second check showed `/recipes/80` with its own title. The check users were deleted; the database is back to 52 recipes, all embedded.
