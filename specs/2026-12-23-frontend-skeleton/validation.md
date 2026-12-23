# Validation — Step 1.4

Run with the backend up (`docker compose up -d --wait`, then the backend per its README) for the manual checks.

- [ ] In `frontend/`, `npm install` succeeds.
- [ ] `npm run dev` starts on port 5173 without errors.
- [ ] With the backend running, the page shows "API: connected".
- [ ] With the backend stopped, the page shows "API: unreachable".
- [ ] Tailwind classes render (a styled element shows its Tailwind styling, not unstyled HTML).
- [ ] `npm test` (Vitest) passes, including both Home page cases.
- [ ] No file but `src/services/api.js` calls `fetch`.
- [ ] README's frontend section matches the actual commands.
