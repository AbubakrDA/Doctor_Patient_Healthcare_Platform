#!/usr/bin/env python
"""Phase 1 verification script: start PostgreSQL, run migrations, run tests."""

import os
import subprocess
import sys
import shutil
from pathlib import Path

# Ensure we are in backend dir
BACKEND = Path(__file__).parent
os.chdir(BACKEND)

# Start pgserver
print("Starting pgserver...")
from pgserver import PostgresServer
pgdata = Path("./.pgtest")
if pgdata.exists():
    shutil.rmtree(pgdata)
pgdata.mkdir()

pgserver = PostgresServer(pgdata, cleanup_mode="stop")
pgserver.ensure_pgdata_inited()
pgserver.ensure_postgres_running()
uri = pgserver.get_uri(database=None)
print(f"PostgreSQL URI: {uri}")

os.environ["DATABASE_URL"] = uri
# Also set for alembic config reading
os.environ["APP_ENV"] = "development"

# Run alembic upgrade
print("Running alembic upgrade head...")
result = subprocess.run(
    [sys.executable, "-m", "alembic", "upgrade", "head"],
    capture_output=True, text=True, env=os.environ
)
if result.returncode != 0:
    print("Alembic upgrade failed:")
    print(result.stdout)
    print(result.stderr)
    pgserver.cleanup()
    sys.exit(1)
print("Alembic upgrade succeeded")

# Run pytest
print("Running pytest...")
result = subprocess.run(
    [sys.executable, "-m", "pytest", "-q"],
    capture_output=True, text=True, env=os.environ
)
print(result.stdout)
print(result.stderr)

# Cleanup
pgserver.cleanup()
shutil.rmtree(pgdata, ignore_errors=True)

if result.returncode != 0:
    print("Pytest failed")
    sys.exit(1)

print("All Phase 1 checks passed")
