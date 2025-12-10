#!/usr/bin/env python3
"""
Migration runner for WayBigger backend.

Runs all SQL migration files in order from backend/migrations/.
Safe for production and CI environments.

Usage:
    python scripts/run_migrations.py
    # or from backend/:
    python scripts/run_migrations.py

Environment Variables:
    DATABASE_URL: PostgreSQL connection URL (required)
"""

import os
import sys
import psycopg
from pathlib import Path
import logging
from typing import List

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_migration_files() -> List[Path]:
    """Get all migration files in sorted order"""
    migrations_dir = Path(__file__).parent.parent / "migrations"
    if not migrations_dir.exists():
        logger.error(f"Migrations directory not found: {migrations_dir}")
        return []

    sql_files = sorted(migrations_dir.glob("*.sql"))
    logger.info(f"Found {len(sql_files)} migration files: {[f.name for f in sql_files]}")
    return sql_files

def run_migration(conn, migration_file: Path) -> bool:
    """Run a single migration file"""
    logger.info(f"Running migration: {migration_file.name}")

    try:
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql = f.read()

        # Run in a transaction
        with conn.cursor() as cursor:
            cursor.execute(sql)
            conn.commit()

        logger.info(f"✓ Successfully ran migration: {migration_file.name}")
        return True

    except Exception as e:
        logger.error(f"✗ Failed to run migration {migration_file.name}: {e}")
        conn.rollback()
        return False

def main():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        logger.error("DATABASE_URL environment variable is required")
        sys.exit(1)

    migration_files = get_migration_files()
    if not migration_files:
        logger.warning("No migration files found")
        sys.exit(0)

    try:
        logger.info("Connecting to database...")
        with psycopg.connect(database_url) as conn:
            logger.info("Connected successfully")

            success_count = 0
            for migration_file in migration_files:
                if run_migration(conn, migration_file):
                    success_count += 1
                else:
                    logger.error("Migration failed, stopping")
                    sys.exit(1)

            logger.info(f"Successfully ran {success_count}/{len(migration_files)} migrations")

    except Exception as e:
        logger.error(f"Database connection or migration error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
