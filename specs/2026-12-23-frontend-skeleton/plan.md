# Plan — Step 1.4: Frontend skeleton

1. **Scaffold the frontend**
   - `npm create vite@latest frontend -- --template react` (JavaScript, not TS).
   - Install `react-router-dom`, `tailwindcss`, `@tailwindcss/vite`.
   - Wire the Tailwind Vite plugin into `vite.config.js`; replace `src/index.css` with `@import "tailwindcss";`.
   - Create empty `src/components/`, `src/pages/` folders.
   - Commit: "Scaffold frontend with Vite, React and Tailwind"

2. **Router and Home page**
   - `src/main.jsx`: wrap `<App />` in `<BrowserRouter>`.
   - `src/App.jsx`: a single `<Routes>` with `<Route path="/" element={<Home />} />`.
   - `src/pages/Home.jsx`: on mount, calls `checkHealth()`; shows "Checking API…", "API: connected", or "API: unreachable" depending on the result.
   - Commit: "Add router and Home page with API health check"

3. **`services/api.js`**
   - Reads `import.meta.env.VITE_API_URL` (default `http://localhost:8000`).
   - `export async function checkHealth()`: `fetch(`${API_URL}/api/health`)`, returns `true` if the response is ok, `false` otherwise (including a thrown network error, caught internally).
   - Commit: "Add api.js with checkHealth"

4. **Env**
   - Add `VITE_API_URL=http://localhost:8000` to `.env.example` (and the local `frontend/.env` — gitignored — for dev).
   - Confirm Vite reads it (it loads `.env` from the directory `npm run dev` runs in, i.e. `frontend/`).
   - Commit: "Add VITE_API_URL to env example"

5. **Tests**
   - Install `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom`.
   - `vite.config.js`: add the `test` block (`environment: "jsdom"`, globals or explicit imports — explicit, to match plain JS without a global-types setup).
   - `src/pages/Home.test.jsx`: mock `services/api.js`'s `checkHealth` to resolve `true`, then `false`; assert the two rendered states.
   - Run `npm test` (or `npx vitest run`), confirm both pass.
   - Commit: "Add Vitest tests for Home page health check"

6. **README**
   - Add the "Frontend" quick-start section (`npm install`, `npm run dev`, port 5173; `npm test`), matching the CLAUDE.md "Local environment" section already there.
   - Commit: "Document frontend quick start in README"
