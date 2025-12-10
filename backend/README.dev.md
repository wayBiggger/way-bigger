# Backend Development Quickstart

## Prerequisites

- Python 3.11+
- PostgreSQL (for full features) or SQLite (for basic testing)
- Docker & Docker Compose (recommended for full stack)

## Install

```bash
cd backend
pip install -r requirements.txt
```

## Database Setup

### Option 1: Docker Compose (Recommended)

```bash
# Start PostgreSQL and Redis
docker compose up -d postgres redis

# Set DATABASE_URL
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/project_learning_platform"
```

### Option 2: Local PostgreSQL

```bash
# Install PostgreSQL locally and create database
createdb project_learning_platform

# Set DATABASE_URL
export DATABASE_URL="postgresql://your_user:your_pass@localhost:5432/project_learning_platform"
```

## Run Migrations

**Important:** Always run migrations before starting the backend.

```bash
# Run all migrations in order
python scripts/run_migrations.py

# Or run individually (not recommended):
# psql "$DATABASE_URL" -f backend/migrations/0001_create_enums.sql
# psql "$DATABASE_URL" -f backend/migrations/0002_base_tables.sql
# etc.
```

## Bootstrap Dev Database (Optional)

For quick local development, you can bootstrap all tables without running full migrations:

```bash
# ONLY for local development - NEVER in production!
python scripts/bootstrap_dev_db.py
```

This creates tables using SQLAlchemy metadata (bypasses migrations).

## Run the Backend

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Visit: http://localhost:8000/docs

## Run Tests

### Smoke Tests (Startup & Auth)
```bash
cd backend
PYTHONPATH=. pytest tests/test_startup_smoke.py -v
```

### All Tests
```bash
cd backend
PYTHONPATH=. pytest -v
```

## Full Stack Development

```bash
# Start all services
docker compose up --build

# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Team Workflow

### Branching
- Feature branches: `feature/<short-desc>` (e.g., `feature/add-user-profiles`)
- Bug fixes: `fix/<short-desc>` (e.g., `fix/enum-migration`)
- Always branch from `main`

### Development Process
1. Create branch from `main`
2. Make changes
3. Run migrations: `python scripts/run_migrations.py`
4. Run tests: `pytest backend/tests/`
5. Commit with clear messages
6. Push and create PR
7. CI will run migrations + tests automatically

### Pull Requests
- Require 1 reviewer approval
- CI must pass (migrations + tests)
- Squash merge to `main`
- Delete branch after merge

### Database Changes
- **Schema changes:** Create new migration files in `backend/migrations/`
- **Data changes:** Use migration files for consistency
- **Enum changes:** Always use migration files (never runtime)
- **Test data:** Add to migration files or use fixtures

## Troubleshooting

### Backend Won't Start
- Check logs: `docker compose logs backend`
- Verify migrations: `python scripts/run_migrations.py`
- Check DATABASE_URL: `echo $DATABASE_URL`

### Tests Fail
- Ensure migrations are run
- Check DATABASE_URL
- Run smoke test first: `pytest tests/test_startup_smoke.py`

### Database Issues
- Reset dev DB: `docker compose down -v && docker compose up -d postgres`
- Run migrations again: `python scripts/run_migrations.py`

## Rollback Procedures

### Code Changes
```bash
# Revert specific commits
git revert <commit-hash>
```

### Database Changes
```bash
# Backup first
pg_dump "$DATABASE_URL" > backup.sql

# For schema changes, restore from backup or create reverse migration
psql "$DATABASE_URL" < backup.sql
```

### Migration Issues
- If a migration fails, check the SQL file for syntax errors
- Use `psql` directly to debug: `psql "$DATABASE_URL" -f backend/migrations/XXXX_file.sql`

---

# Database Architecture

## Enums
All PostgreSQL enums are managed via migrations (not runtime):
- `userrole`: STUDENT, MENTOR, ADMIN
- `projectdifficulty`: BEGINNER, INTERMEDIATE, ADVANCED
- `projectstatus`: DRAFT, PUBLISHED, RETIRED
- `projectrole`: LEADER, FRONTEND_DEVELOPER, BACKEND_DEVELOPER, UI_UX_DESIGNER, DATA_SCIENTIST, DEVOPS_ENGINEER, CONTRIBUTOR
- `participantstatus`: ONLINE, AWAY, BUSY, OFFLINE

## Tables
Core tables are created in order:
1. **Base tables** (users, projects, etc.)
2. **Dependent tables** (gamification, mentorship)
3. **Advanced features** (collaboration, challenges)

## Indexes
Performance indexes are created on frequently queried columns.

## Seeds
Default data (badges, achievements, skill trees) is seeded via migrations.
