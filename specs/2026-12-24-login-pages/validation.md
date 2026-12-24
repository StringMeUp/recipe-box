# Step 3.2: Login pages: validation

Run with `docker compose up -d --wait`, the backend and `npm run dev` running.

```bash
git diff --name-only main...HEAD
cd frontend && npm test && npm run lint && npm run build
```

- [x] The diff lists only `specs/`, `README.md` and `frontend/src/`
- [x] `npm test`, `npm run lint` and `npm run build` pass (18 tests)
- [x] Each of these makes a test fail when broken on purpose (then put back): sending the token, deleting it on `401`, returning to the remembered page
- [x] In the browser: register a new user, see the email in the header, log out, log in again, and see the token in `localStorage` while logged in and gone after logging out
- [x] A wrong password and a taken email each show the backend's message
- [x] With a broken token put in `localStorage` by hand, a reload shows the login page with the visitor header, and no token remains

The browser checks were run in Chrome with a throwaway user, which was deleted afterward. The token was checked through `localStorage.length` (1 while logged in, 0 after logging out), because the browser tool hides the token's value. `useAuth` sits in its own `components/useAuth.js` instead of `AuthProvider.jsx`, because the linter's `only-export-components` rule wants a component file to export only components.
