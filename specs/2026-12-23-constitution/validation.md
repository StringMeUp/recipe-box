# Step 1.1: Constitution: validation

```bash
git diff --name-only main...HEAD
grep -c '^## Phase' specs/roadmap.md
grep -c '^### ' specs/roadmap.md
grep -rniE 'news|rss|feed|article' specs/mission.md specs/tech-stack.md specs/roadmap.md CLAUDE.md README.md .env.example
```

- [x] The diff lists only `specs/`, `CLAUDE.md`, `README.md` and `.env.example`
- [x] The roadmap has 10 phases and 20 steps
- [x] The last command prints nothing, so nothing is left over from the old topic
- [x] Every minimum requirement of the brief has a step:
  - 5 tables with both kinds of relationship, by migrations, with seed data: 2.1, 2.2
  - authentication: 3.1, 3.2
  - CRUD from React through the API, with validation: 4.1, 4.2, 5.1, 5.2
  - tests in CI: 1.5, then every step
  - n8n: 6.1
  - MCP with 3 tools, one a write: 7.1
  - RAG with sources: 8.1, 8.2
  - deployment and CI/CD: 9.1, 9.2
  - README: 10.1
- [x] `.env.example` holds only local values, no real secret
- [ ] I have read the constitution and agree with it
