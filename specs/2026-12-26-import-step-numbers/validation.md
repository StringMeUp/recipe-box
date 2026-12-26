# Step 10.3: Step numbers in imported recipes: validation

```bash
cd backend && pytest && cd ../frontend && npm test
# local database, after alembic upgrade head (expect 0):
docker compose exec -T postgres psql -U app -d recipes -Atc "select count(*) from recipes where owner_id is null and steps ~* '(^|\n)\s*(step\s*)?[0-9]+\s*[.):]?\s*(\n|$)'"
```

Before the commit:
- [x] Backend and frontend tests pass (295 and 83). Breaking the migration on purpose (no `owner_id IS NULL`) made its test fail
- [x] Locally, after the migration (`0004 -> 0005`), no imported recipe has a number-only line (was 13)
- [x] `/ui-check` locally: the 24 recipes of the first two screens have no step that is only a number; every page, logged in and out, desktop and phone; only the expected `404` on `/recipes/999999`
- [x] 9.5's post-merge boxes are ticked (the 06:00 import box stays open until 27 Dec)
- [x] Roadmap: 10.3 ✅, 10.4–10.6 renumbered

After you merge (CI deploys and runs the migration; checked on 26 Dec, after PR #36; ticked in step 9.6's commit):
- [x] The live Shakshouka (`/recipes/25`) shows 8 steps without bare numbers
