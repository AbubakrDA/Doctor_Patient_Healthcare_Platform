#!/usr/bin/env python
"""Phase 1 verification script: start PostgreSQL, run migrations, verify, run tests."""

import os
import subprocess
import sys
import shutil
from pathlib import Path

BACKEND = Path(__file__).parent
os.chdir(BACKEND)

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
os.environ["APP_ENV"] = "development"

print("Running alembic upgrade head...")
result = subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], capture_output=True, text=True, env=os.environ)
if result.returncode != 0:
    print(result.stdout)
    print(result.stderr)
    pgserver.cleanup()
    sys.exit(1)
print("Alembic upgrade succeeded")

print("Running migration verification...")
result = subprocess.run([sys.executable, "-m", "scripts.verify_migrations"], capture_output=True, text=True, env=os.environ)
print(result.stdout)
print(result.stderr)
if result.returncode != 0:
    pgserver.cleanup()
    sys.exit(1)

print("Running pytest...")
result = subprocess.run([sys.executable, "-m", "pytest", "-q"], capture_output=True, text=True, env=os.environ)
print(result.stdout)
print(result.stderr)

pgserver.cleanup()
shutil.rmtree(pgdata, ignore_errors=True)

if result.returncode != 0:
    print("Pytest failed")
    sys.exit(1)

print("All Phase 1 checks passed")
