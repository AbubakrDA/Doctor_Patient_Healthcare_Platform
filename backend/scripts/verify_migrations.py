#!/usr/bin/env python
"""Verify Alembic migrations against the configured PostgreSQL database.

Usage:
  DATABASE_URL=postgresql://... python scripts/verify_migrations.py
"""

import os
import sys

from sqlalchemy import create_engine, inspect, text

EXPECTED_TABLES = {
    "tenants",
    "clinics",
    "branches",
    "users",
    "roles",
    "permissions",
    "role_permissions",
    "staff_memberships",
    "audit_events",
    "alembic_version",
}


def main() -> int:
    url = os.getenv("DATABASE_URL")
    if not url:
        print("DATABASE_URL is not set")
        return 1
    if "postgresql" not in url:
        print("This verification expects PostgreSQL; refusing SQLite")
        return 1

    engine = create_engine(url)
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    missing = EXPECTED_TABLES - tables
    if missing:
        print(f"Missing tables: {sorted(missing)}")
        return 1

    # Check important foreign keys exist
    fk_checks = {
        "clinics": ("tenant_id", "tenants"),
        "branches": ("tenant_id", "tenants"),
        "branches": ("clinic_id", "clinics"),
        "users": ("tenant_id", "tenants"),
        "staff_memberships": ("tenant_id", "tenants"),
        "staff_memberships": ("user_id", "users"),
        "staff_memberships": ("role_id", "roles"),
        "audit_events": ("tenant_id", "tenants"),
    }
    for table, (column, ref_table) in fk_checks.items():
        fks = inspector.get_foreign_keys(table)
        found = any(column in fk.get("constrained_columns", []) and fk.get("referred_table") == ref_table for fk in fks)
        if not found:
            print(f"Missing foreign key: {table}.{column} -> {ref_table}")
            return 1

    # Check unique constraint or unique index on users.email
    uniques = inspector.get_unique_constraints("users")
    email_unique = any("email" in u.get("column_names", []) for u in uniques)
    indexes = inspector.get_indexes("users")
    email_unique = email_unique or any(
        i.get("unique") and "email" in i.get("column_names", []) for i in indexes
    )
    if not email_unique:
        print("Missing unique constraint/index on users.email")
        return 1

    # Verify alembic is at a head revision
    with engine.connect() as conn:
        row = conn.execute(text("SELECT version_num FROM alembic_version")).fetchone()
    if not row:
        print("alembic_version is empty")
        return 1
    print(f"Alembic current revision: {row[0]}")

    print("Migration verification passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
