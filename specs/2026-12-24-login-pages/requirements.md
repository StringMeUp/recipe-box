# Step 3.2: Login pages: requirements

## Context
The backend can register, log in and answer `me` since 3.1. This step gives the frontend the same: register and login pages, log out, and the token in `services/api.js`. It also adds the guard that later pages use to send a visitor to the login page: the recipe form, "My recipes" and "My favorites" (5.2) and "Ask" (8.2).

## Scope in
- `services/api.js`:
  - keeps the token in `localStorage` and sends it as `Authorization: Bearer <token>`
  - `register(email, password)`, `login(email, password)` (saves the token), `logout()` (deletes it), `getMe()`
  - when a request that sent a token gets `401`, it deletes the token and calls a handler the app registers, which clears the user and shows the login page
  - an error carries the backend's `detail` message, so pages can show it
- An auth context (`AuthProvider` and `useAuth()`): holds the logged-in user, loads it with `getMe()` on start when a token exists, and offers `login`, `register` and `logout`.
- `RequireAuth`: wraps a protected page. A visitor goes to `/login`, which remembers the page they wanted.
- `/login` page: email and password. Success goes back to the remembered page, or home. A wrong email or password shows the backend's message.
- `/register` page: email and password. Success logs the new user in and goes home. A taken email shows the backend's message.
- A header on every page: "Log in" and "Register" links for a visitor; the email and a "Log out" button for a logged-in user. "Log out" deletes the token and goes home.
- Forms use browser checks: `required`, `type="email"`, password `minLength` 8 and `maxLength` 128. The submit button is disabled while sending.
- Vitest tests:
  - `api.js`: login saves the token, a later request sends it, logout deletes it, a `401` on a request with a token deletes it and calls the handler, and a `401` from a wrong password doesn't
  - login page: success goes to the remembered page, failure shows the message
  - register page: success logs in and goes home, a taken email shows the message
  - `RequireAuth`: a visitor is sent to `/login`, a logged-in user sees the page
  - header: the right links for a visitor and a logged-in user, and "Log out" logs out

## Scope out
- The pages that will be protected (5.2, 8.2). In this step `RequireAuth` is used only in its tests.
- Password reset, "remember me", refresh tokens, a password strength meter

## Decisions
- Only the guard is built now, with no placeholder page. Real pages use it from 5.2. (User's choice)
- After registering, the user is logged in at once. (User's choice)
- After logging in, the user returns to the page that sent them to log in, or home. (User's choice)
- Forms rely on the browser's built-in checks plus the backend's error message, with no form library. (User's choice)
- A `401` only logs out when a token was sent. A wrong password at login is also `401`, and must show an error rather than reload the login page.
- The logged-in user lives in a React context, so the header and the guard read the same state without passing it down through every page.
