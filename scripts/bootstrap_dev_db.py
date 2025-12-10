#!/usr/bin/env python3
# scripts/bootstrap_dev_db.py
"""
Bootstrap local dev DB: create all tables/types for current models.

WARNING: This script is ONLY for local development!
- DO NOT run in production or CI environments
- Requires DATABASE_URL environment variable
- Will create all tables and types using SQLAlchemy metadata

Usage:
    export DATABASE_URL="postgresql://user:pass@localhost:5432/db"
    python scripts/bootstrap_dev_db.py
"""

import os
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

def is_safe_environment() -> bool:
    """Check if we're in a safe environment to run bootstrap"""
    # Check for Docker environment
    if os.path.exists("/.dockerenv") or os.environ.get("RUNNING_IN_DOCKER"):
        print("ERROR: Refusing to run in Docker container. This script is for local dev only.")
        return False

    # Check for production indicators
    if os.environ.get("PRODUCTION") or os.environ.get("DJANGO_ENV") == "production":
        print("ERROR: Refusing to run in production environment.")
        return False

    # Check DATABASE_URL contains localhost/dev indicators
    db_url = os.environ.get("DATABASE_URL", "")
    if "localhost" not in db_url and "127.0.0.1" not in db_url and "dev" not in db_url.lower():
        print("WARNING: DATABASE_URL doesn't appear to be a local/dev database.")
        confirm = input("Continue anyway? [y/N]: ")
        if confirm.lower() != 'y':
            return False

    return True

def main():
    if not is_safe_environment():
        sys.exit(1)

    # Check DATABASE_URL
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("ERROR: DATABASE_URL environment variable is required")
        print("Example: export DATABASE_URL='postgresql://user:pass@localhost:5432/dev_db'")
        sys.exit(1)

    print("Database URL:", db_url.replace(db_url.split('@')[0].split('://')[1], "***:***"))
    print()

    # Confirm action
    confirm = input("This will create all tables and types in the database. Continue? [y/N]: ")
    if confirm.lower() != 'y':
        print("Aborted.")
        return

    try:
        # Import after path setup
        from app.core.database import Base, engine
        print("Creating tables and types...")
        Base.metadata.create_all(bind=engine)
        print("✅ Dev database bootstrapped successfully!")
        print("You can now run the backend locally.")

    except Exception as e:
        print(f"❌ Bootstrap failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
