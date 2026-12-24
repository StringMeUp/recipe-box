# Step 2.1: Users and tags: plan

1. **Models**
   - `app/models/user.py` (`User`) and `app/models/tag.py` (`Tag`) with SQLAlchemy 2 `Mapped[...]` columns, matching `requirements.md`.
   - `app/models/__init__.py` imports both. `alembic/env.py` imports `app.models`, so `Base.metadata` contains them.
   - Commit: "Add User and Tag models"

2. **Migration**
   - `alembic/versions/0001_users_and_tags.py`, written by hand: both tables, the unique constraints, the lower-case check, the five tags with `op.bulk_insert`, and a `downgrade` that drops both tables.
   - `env.py`: use the URL already in the Alembic config if one is set, else the settings.
   - Check `alembic upgrade head`, `alembic downgrade base` and `alembic upgrade head` again on `recipes`.
   - Commit: "Add migration for users and tags"

3. **Test setup**
   - `conftest.py`: a session fixture that runs `downgrade base` and `upgrade head` on `recipes_test`, and a `db` fixture that opens a session in a transaction and rolls it back afterward.
   - The existing health tests still pass.
   - Commit: "Build the test database from migrations"

4. **Tests**
   - `tests/test_schema.py`: duplicate email, upper-case email, the five tags, and models matching the migrations.
   - Check that each test can fail: drop the constraint or a seed row on purpose, see it fail, put it back.
   - Commit: "Test the users and tags schema"

5. **README**
   - The backend section says that `alembic upgrade head` now creates tables, and that tests migrate `recipes_test` themselves.
   - Commit: "Note migrations in the README"
