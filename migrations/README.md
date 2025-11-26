Alembic migrations are stored in `alembic/`.

To run migrations locally:

1. Install alembic:

   ```bash
   pip install alembic
   ```

2. Set `DATABASE_URL` environment variable, for example for SQLite:

   ```bash
   export DATABASE_URL=sqlite:///./app.db
   ```

3. Run migration:

   ```bash
   alembic upgrade head
   ```

For Postgres, set `DATABASE_URL` to a postgres URL and ensure `psycopg2-binary` is installed.
