# Validation — Step 1.4

Run with the backend up (`docker compose up -d --wait`, then the backend per its README) for the manual checks.

- [x] In `frontend/`, `npm install` succeeds.
- [x] `npm run dev` starts on port 5173 without errors.
- [ ] With the backend running, the page shows "API: connected".
- [ ] With the backend stopped, the page shows "API: unreachable".
- [ ] Tailwind classes render (a styled element shows its Tailwind styling, not unstyled HTML).
- [x] `npm test` (Vitest) passes, including both Home page cases.
- [x] No file but `src/services/api.js` calls `fetch`.
- [x] README's frontend section matches the actual commands.
