# Step 3.2: Login pages: validation

Run with `docker compose up -d --wait`, the backend and `npm run dev` running.

```bash
git diff --name-only main...HEAD
cd frontend && npm test && npm run lint && npm run build
```

- [ ] The diff lists only `specs/`, `README.md` and `frontend/src/`
- [ ] `npm test`, `npm run lint` and `npm run build` pass
- [ ] Each of these makes a test fail when broken on purpose (then put back): sending the token, deleting it on `401`, returning to the remembered page
- [ ] In the browser: register a new user, see the email in the header, log out, log in again, and see the token in `localStorage` while logged in and gone after logging out
- [ ] A wrong password and a taken email each show the backend's message
- [ ] With a broken token put in `localStorage` by hand, a reload shows the login page with the visitor header, and no token remains
