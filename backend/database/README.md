# Database Migrations

This directory contains Alembic migrations for the HomeView AI database schema.

## Quick Start

### Local Development

**Option 1: Auto-create tables (quick start, no migrations)**

```bash
# Just start the app - tables are auto-created on startup
cd backend
python -m uvicorn api.main:app --reload
```

**Option 2: Use migrations (recommended for production-like workflow)**

```bash
# Apply all migrations
cd backend
python migrate.py upgrade

# Or on Windows:
cd backend
.\migrate.ps1 upgrade

# Then start the app with migrations enabled
$env:USE_MIGRATIONS="true"
python -m uvicorn api.main:app --reload
```

### First-Time Setup

If you're starting fresh:

```bash
# 1. Make sure you have a database
# SQLite (automatic):
export DATABASE_URL="sqlite:///./homerview_ai.db"

# OR Postgres (via docker-compose):
docker-compose up -d postgres
export DATABASE_URL="postgresql+psycopg2://homerview:homerview@localhost:5432/homerview_db"

# 2. Run migrations
cd backend
python migrate.py upgrade

# 3. Verify
python migrate.py current
# Should show: 001_initial (head)

# 4. Start the app
python -m uvicorn api.main:app --reload
```

### Production (Cloud Run + Cloud SQL)

1. Set `DATABASE_URL` environment variable to your Cloud SQL connection string
2. Run migrations before deploying:
   ```bash
   python migrate.py upgrade
   ```
3. Update `api/main.py` startup to use migrations:
   ```python
   init_db(use_migrations=True)
   ```

## Migration Commands

### Apply migrations

```bash
# Apply all pending migrations
python migrate.py upgrade

# Apply up to a specific revision
python migrate.py upgrade <revision_id>
```

### Rollback migrations

```bash
# Rollback one migration
python migrate.py downgrade

# Rollback to a specific revision
python migrate.py downgrade <revision_id>

# Rollback all migrations
python migrate.py downgrade base
```

### View migration status

```bash
# Show current database version
python migrate.py current

# Show migration history
python migrate.py history
```

### Create new migrations

```bash
# Auto-generate migration from model changes
python migrate.py create "add user preferences table"

# This will:
# 1. Compare your SQLAlchemy models to the current database schema
# 2. Generate a migration file in database/migrations/versions/
# 3. You should review and edit the generated file before applying it
```

## Migration Files

- **`env.py`**: Alembic environment configuration

  - Reads `DATABASE_URL` from environment
  - Imports all models for autogenerate
  - Handles both SQLite and Postgres

- **`script.py.mako`**: Template for new migration files

- **`versions/`**: Individual migration scripts
  - `20251209_initial_schema.py`: Initial schema with all core tables

## Database Schema

### Tables

1. **`users`**: User accounts and authentication

   - Email, password, usage limits, billing info

2. **`guides`**: User-saved DIY guides (for billing/history)

   - Links to users, stores guide JSON, tracks cost

3. **`transactions`**: Billing events

   - Tracks API usage costs per user

4. **`activity`**: User activity analytics

   - Logs user actions for analytics

5. **`project_sessions`**: Session-based DIY projects
   - Stores conversation history, guide data, dimensions
   - Keyed by `session_id` (UUID)
   - JSON columns for flexible storage (JSONB on Postgres)

## Environment Variables

Set `DATABASE_URL` to control which database to use:

### Local Development (SQLite)

```bash
DATABASE_URL=sqlite:///./homerview_ai.db
```

### Local Development (Postgres via docker-compose)

```bash
DATABASE_URL=postgresql+psycopg2://homerview:homerview@localhost:5432/homerview_db
```

### Cloud Run + Cloud SQL (Postgres)

```bash
# Using Unix socket (recommended for Cloud Run)
DATABASE_URL=postgresql+pg8000://user:password@/dbname?host=/cloudsql/project:region:instance

# Using TCP (if using Cloud SQL Proxy)
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/dbname
```

## Best Practices

### Development Workflow

1. **Make model changes** in `models/*.py`
2. **Generate migration**: `python migrate.py create "description"`
3. **Review the generated file** in `database/migrations/versions/`
4. **Test the migration**: `python migrate.py upgrade`
5. **Test rollback**: `python migrate.py downgrade`
6. **Commit both** the model changes and migration file

### Production Deployment

1. **Always run migrations** before deploying new code
2. **Test migrations** on a staging database first
3. **Backup database** before running migrations in production
4. **Use `use_migrations=True`** in `init_db()` to prevent auto-create

### Migration Safety

- **Always review** auto-generated migrations before applying
- **Test rollback** (`downgrade`) for every migration
- **Avoid data loss**: Use batch operations for large tables
- **Add indexes carefully**: They can lock tables on large datasets

## Troubleshooting

### "Table already exists" error

If you previously used `create_all()` and now want to use migrations:

```bash
# Mark the database as being at the initial migration
python migrate.py upgrade 001_initial --sql > /dev/null
alembic stamp 001_initial
```

### Migration conflicts

If you have multiple migration branches:

```bash
# Show current state
python migrate.py current

# Merge branches
alembic merge heads -m "merge branches"
```

### Reset database (development only!)

```bash
# SQLite
rm homerview_ai.db
python migrate.py upgrade

# Postgres
psql -U homerview -d homerview_db -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
python migrate.py upgrade
```
