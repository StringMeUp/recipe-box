-- n8n's database role (step 8.2): it reads recipes and writes only their embedding.
-- Run by hand after `alembic upgrade head`; running it again is safe. Locally:
--   docker compose exec -T postgres psql -U app -d recipes < n8n/rag-role.sql
-- Then set its password, which psql asks for, so it's in no file or command:
--   docker compose exec postgres psql -U app -d recipes -c '\password n8n_rag'
-- Plain SQL, no psql commands, so the tests run this same file.

-- Roles belong to the whole server, so it may exist already (from another database).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'n8n_rag') THEN
        CREATE ROLE n8n_rag LOGIN;
    END IF;
    EXECUTE format('GRANT CONNECT ON DATABASE %I TO n8n_rag', current_database());
END
$$;

GRANT USAGE ON SCHEMA public TO n8n_rag;

-- Reading: recipes and their tags. Nothing on users (password hashes) or favorites.
GRANT SELECT ON recipes, tags, recipe_tags TO n8n_rag;

-- Writing: only the embedding column. No INSERT, DELETE or other columns.
GRANT UPDATE (embedding) ON recipes TO n8n_rag;

-- Limits (step 9.3): on Render the database is reachable from all of n8n Cloud, so a stolen
-- login can't use up the free database's connections or tie it up with a long query.
ALTER ROLE n8n_rag CONNECTION LIMIT 5;
ALTER ROLE n8n_rag SET statement_timeout = '10s';
