# Step 9.4: Rate limits: validation

```bash
cd backend && pytest && cd ../frontend && npm test && npm run lint
# local, with the backend running:
for i in $(seq 11); do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"x@example.com","password":"wrongpass"}'; done
```

- [x] Backend and frontend tests pass (289 and 83), and lint is clean
- [x] Local `curl`: ten `401`s, then `429` with `retry-after: 60` and the message
- [x] Locally in the browser: the 11th login shows "Too many tries. Please wait a minute and try again."
- [x] `/ui-check` locally: no console errors or failed requests besides the expected ones (the `429` on login and the `404` on `/recipes/999999`); desktop and phone screenshots. Ask fell back to keyword results because the local n8n answered the backend's Ask secret with `403`, a local credential mismatch that 9.4 didn't cause (the fallback itself worked)
- [x] Roadmap: 9.4 Rate limits ✅, CI is 9.5, remote MCP is 9.6
- [ ] 9.3's open check: the 06:00 "Import recipes" run on n8n Cloud on 27 Dec succeeded (seen through `n8n-mcp`). Still open at commit time: the Cloud workflow was created on 26 Dec at 10:18, so its first 06:00 run is on 27 Dec. Checked at the start of 9.5
- [x] After you merge and deploy (by hand, CI deploys come in 9.5): 11 logins to the live API, each with a different fake `X-Forwarded-For`, give `429` on the 11th. Checked at the start of 9.5 and noted there (ticked in 10.5: 9.5's validation shows `429` on the 11th)
