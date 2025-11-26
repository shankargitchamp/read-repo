Container deployment and DB migrations

1. Build and run containers locally with docker-compose:

```bash
# from repository root
docker-compose build
docker-compose up -d
```

2. Run Alembic migrations against the Postgres service:

```bash
# set DATABASE_URL to point at the db service
export DATABASE_URL=postgresql://amx:amxpass@localhost:5432/amxdb
pip install alembic psycopg2-binary
alembic upgrade head
```

3. Access the web UI at http://localhost:8000

4. To run orchestrator inside the container:

```bash
# open a shell in the orchestrator container
docker-compose exec orchestrator bash
python orchestrator.py --repo /app/demo_repo --output /data/results.json
```

Notes:
- Adjust `DATABASE_URL` and credentials for production.
- Persist `results.json` to a shared volume if you want the web UI to read it.
