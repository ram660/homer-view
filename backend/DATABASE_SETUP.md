# Database Setup Guide

Complete guide for setting up the database-backed session system for HomeView AI.

## What Changed

We've upgraded from **in-memory sessions** to **database-backed sessions** that persist across restarts and work in production.

### New Components

1. **SQLAlchemy Model**: `ProjectSessionDB` in `models/project_session_db.py`

   - Stores sessions, messages, guide data, dimensions, and images
   - Works with both SQLite (local) and Postgres (production)

2. **Updated SessionManager**: `services/session_manager.py`

   - Now reads/writes to database instead of in-memory dict
   - Same public API, so existing code works unchanged

3. **Alembic Migrations**: `database/migrations/`

   - Version-controlled schema changes
   - Safe for production deployments

4. **Migration Tools**:
   - `migrate.py` - Python CLI for migrations
   - `migrate.ps1` - PowerShell wrapper for Windows
   - `test_migrations.py` - Verify setup is correct

---

## Quick Start (Local Development)

### Option 1: SQLite (Easiest)

```bash
cd backend

# Set database URL (or add to .env)
export DATABASE_URL="sqlite:///./homerview_ai.db"

# Run migrations
python migrate.py upgrade

# Verify
python test_migrations.py

# Start app
python -m uvicorn api.main:app --reload
```

### Option 2: Postgres (Production-like)

```bash
# Start Postgres via docker-compose
docker-compose up -d postgres

# Set database URL
export DATABASE_URL="postgresql+psycopg2://homerview:homerview@localhost:5432/homerview_db"

# Run migrations
cd backend
python migrate.py upgrade

# Verify
python test_migrations.py

# Start app
python -m uvicorn api.main:app --reload
```

---

## How It Works

### 1. Session Creation

When a user starts a DIY guide:

```python
# In DIYThinkingAgent.generate_guide_streaming
session = session_manager.create_session(project_type="kitchen")
# → Creates ProjectSessionDB row in database
# → Returns Pydantic ProjectSession object
```

### 2. Session Updates

As the guide is generated:

```python
session.add_message("user", "I want to renovate my kitchen")
session.guide_data = guide.dict()
session.dimensions = dimensions.dict()
session_manager.update_session(session)
# → Saves to database
```

### 3. Session Retrieval

On page reload or API call:

```python
session = session_manager.get_session(session_id)
# → Reads from database
# → Returns Pydantic ProjectSession object
```

### 4. Frontend Integration

Already wired! The frontend:

- Sends `session_id` in requests (from `localStorage`)
- Receives `session_id` via SSE `session_update` events
- Can reload guides via `GET /api/v1/design/sessions/{session_id}/guide`

---

## Database Schema

### `project_sessions` Table

| Column             | Type        | Description                        |
| ------------------ | ----------- | ---------------------------------- |
| `id`               | Integer     | Primary key                        |
| `session_id`       | String(64)  | Public UUID (unique, indexed)      |
| `user_id`          | Integer     | Link to user (nullable)            |
| `project_name`     | String(255) | Project name                       |
| `project_type`     | String(64)  | kitchen, bathroom, etc.            |
| `created_at`       | DateTime    | Creation timestamp                 |
| `updated_at`       | DateTime    | Last update timestamp              |
| `messages`         | JSON        | Conversation history               |
| `state`            | JSON        | Project state (phase, steps, etc.) |
| `dimensions`       | JSON        | Room dimensions                    |
| `guide_data`       | JSON        | Full DIYGuide object               |
| `reference_images` | JSON        | Image metadata                     |

**JSON columns** become **JSONB** on Postgres (fast, queryable) and **TEXT** on SQLite.

---

## Migration Commands

### Apply Migrations

```bash
python migrate.py upgrade          # Apply all pending
python migrate.py upgrade 001_initial  # Apply up to specific version
```

### Rollback Migrations

```bash
python migrate.py downgrade        # Rollback one
python migrate.py downgrade base   # Rollback all
```

### View Status

```bash
python migrate.py current          # Show current version
python migrate.py history          # Show all migrations
```

### Create New Migration

```bash
# 1. Edit models in models/*.py
# 2. Generate migration
python migrate.py create "add user preferences"

# 3. Review generated file in database/migrations/versions/
# 4. Test it
python migrate.py upgrade
python migrate.py downgrade
python migrate.py upgrade
```

---

## Production Deployment (Cloud Run + Cloud SQL)

### 1. Create Cloud SQL Instance

```bash
gcloud sql instances create homerview-db \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=us-central1

gcloud sql databases create homerview_ai --instance=homerview-db
gcloud sql users create homerview --instance=homerview-db --password=SECURE_PASSWORD
```

### 2. Run Migrations

```bash
# Via Cloud SQL Proxy
./cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432 &
export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@localhost:5432/homerview_ai"
python migrate.py upgrade
```

### 3. Deploy Backend

```bash
gcloud run deploy homerview-backend \
    --image gcr.io/PROJECT/homerview-backend \
    --add-cloudsql-instances PROJECT:REGION:INSTANCE \
    --set-env-vars "DATABASE_URL=postgresql+pg8000://homerview:PASSWORD@/homerview_ai?host=/cloudsql/PROJECT:REGION:INSTANCE" \
    --set-env-vars "USE_MIGRATIONS=true"
```

**Important**: Set `USE_MIGRATIONS=true` in production to prevent auto-create.

---

## Testing

### Run Test Suite

```bash
cd backend
python test_migrations.py
```

This verifies:

- ✅ Database connection
- ✅ Migration status
- ✅ All tables exist
- ✅ Schema is correct
- ✅ CRUD operations work

### Manual Testing

```bash
# Start backend
python -m uvicorn api.main:app --reload

# In another terminal, test session creation
curl -X POST http://localhost:8000/api/v1/design/guide/generate-stream \
  -F "files=@test_image.jpg" \
  -F "transformation_prompt=Renovate my kitchen" \
  -F "project_type=kitchen"

# Check database
sqlite3 homerview_ai.db "SELECT session_id, project_type, created_at FROM project_sessions;"
```

---

## Troubleshooting

### "Table already exists" when running migrations

You previously used `create_all()`. To switch to migrations:

```bash
# Mark database as being at initial migration (without running it)
alembic stamp 001_initial

# Now you can create new migrations
python migrate.py create "my new feature"
```

### "No such table: project_sessions"

Run migrations:

```bash
python migrate.py upgrade
```

### "Could not connect to database"

Check `DATABASE_URL`:

```bash
echo $DATABASE_URL

# SQLite: should be sqlite:///./homerview_ai.db
# Postgres: should be postgresql+psycopg2://user:pass@host:port/db
```

### Migrations fail on Cloud SQL

- Use `pg8000` driver (not `psycopg2`) for Cloud Run
- Ensure `--add-cloudsql-instances` is set
- Check connection string includes `?host=/cloudsql/...`

---

## Next Steps

Now that sessions are DB-backed, you can:

1. **Add user authentication** - Set `user_id` on sessions
2. **List user's projects** - Query `project_sessions` by `user_id`
3. **Move images to GCS** - Replace base64 with URLs
4. **Add analytics** - Query JSON columns for insights
5. **Implement sharing** - Generate shareable links to sessions

See `DEPLOYMENT.md` for full production deployment guide.
