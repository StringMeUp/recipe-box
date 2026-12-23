# Step 1.2: Local services: validation

Before: the old `ai-news` containers are stopped (`docker compose -p ai-news stop`).

```bash
git diff --name-only main...HEAD
docker compose config --quiet
docker compose up -d --wait
docker compose ps
docker compose exec postgres psql -U app -d recipes -c 'select 1'
docker compose exec postgres psql -U app -d recipes -tAc "select datname from pg_database where datname like 'recipes%' order by 1"
curl -s http://localhost:5678/healthz
docker compose down && docker compose up -d --wait
docker compose down -v && docker compose up -d --wait
```

- [ ] The diff lists only `docker-compose.yml`, `docker/`, `README.md` and `specs/`
- [ ] `config --quiet` prints nothing
- [ ] `up -d --wait` ends without an error, and `ps` shows both services `healthy`, on `127.0.0.1` ports only
- [ ] `select 1` answers `1`
- [ ] The database list is `recipes` and `recipes_test`
- [ ] `/healthz` answers `{"status":"ok"}`
- [ ] Both restarts end healthy, and after `down -v` the database list is again `recipes` and `recipes_test`
- [ ] http://localhost:5678 opens n8n's owner setup page
- [ ] The README quick start, followed from a fresh clone, gives the same result
