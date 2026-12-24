# Step 3.2: Login pages: plan

1. **Login pages with tests**
   - `services/api.js`: token storage, a shared request helper, `register`, `login`, `logout`, `getMe`, the `401` handler. `api.test.js`.
   - `components/AuthProvider.jsx` (context and `useAuth`), `components/RequireAuth.jsx`, `components/Header.jsx`, with tests for the guard and the header.
   - `pages/Login.jsx`, `pages/Register.jsx`, with tests. `App.jsx` adds the routes and the header; `main.jsx` wraps the app in `AuthProvider`.
   - Check that the important tests can fail: don't send the token, don't delete it on `401`, ignore the remembered page.
   - README: status line, and how to register and log in in the browser.
   - Commit: "Add register, log in and log out pages"

2. **Wrap-up**
   - Tick `validation.md`, and 3.2 and Phase 3 in the roadmap.
   - Commit: "Mark step 3.2 done"
