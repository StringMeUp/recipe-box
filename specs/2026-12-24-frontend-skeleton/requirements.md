# Requirements — Step 1.4: Frontend skeleton

## Context
First frontend code. No recipe pages yet (that's phase 5) — this step only needs the Vite/React app to start, be styled with Tailwind, and prove it can reach the backend's `GET /api/health`.

## Scope in
- `frontend/` scaffolded with Vite's React (JavaScript) template, per `specs/tech-stack.md`: `src/{components,pages}/`, `src/services/api.js`.
- Tailwind CSS 4 wired in via the Vite plugin (CSS-first config, no `tailwind.config.js` needed).
- React Router installed and wrapping the app in a `BrowserRouter`, with a single route `/` rendering a `Home` page. No other routes, nav bar or placeholder pages — those arrive with the phases that need them (3.2, 5.1, 5.2, 8.2).
- `src/services/api.js`: the only file that calls `fetch`. Exports a `checkHealth()` function that calls `GET {VITE_API_URL}/api/health` (`VITE_API_URL` default `http://localhost:8000`) and returns whether it succeeded.
- `src/pages/Home.jsx`: on mount, calls `checkHealth()` once and renders one of three states — checking, "API: connected", or "API: unreachable".
- `.env.example` gets a `VITE_API_URL` line (frontend, step 1.4) — this is a frontend-only build-time variable, unrelated to the backend's own env vars.
- Vitest + React Testing Library, configured for the Vite project.
  - Test: `Home` shows "API: connected" when `checkHealth` resolves true.
  - Test: `Home` shows "API: unreachable" when `checkHealth` resolves false (health check fails or the backend is down).
- README gets a "Frontend" quick-start section.

## Scope out
- Any real page content (recipes, auth, favorites, ask) — later phases.
- A nav bar or placeholder routes.
- Sending a login token from `api.js` (no login yet — that's step 3.1/3.2).
- CI workflow (step 1.5).
- Any backend change.

## Decisions
- Single `Home` page and a single `/` route for now; no nav bar or placeholder routes (per the user's choice) — keeps this step to only what it needs, and avoids building page shells before their specs exist.
- The health check runs once on mount, no manual retry button (per the user's choice).
- `checkHealth()` returns a boolean (or throws, caught by `Home`) rather than the raw response, since this step only needs connected/unreachable, not the health payload itself.
- Tailwind 4's Vite plugin (`@tailwindcss/vite`) is used instead of PostCSS config, since Tailwind 4 supports this directly and it's the simplest setup.
