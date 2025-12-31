# Backend Database Guide

Complete guide to HomeView AI's database setup, migrations, and management.

---

## Overview

HomeView AI uses **dual database architecture**:

- **SQLite** (local development): Fast, zero-config
- **PostgreSQL** (production): Scalable, multi-user

**Plus**:

- **Firestore** (ADK sessions): Durable agent state persistence

---

## Database Schema

### Tables

#### 1. `users`

User accounts and authentication.

```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 2. `projects`

Renovation projects (legacy, pre-ADK).

```sql
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    user_id TEXT REFERENCES users(id),
    title TEXT,
    description TEXT,
    status TEXT,  -- 'planning', 'in_progress', 'completed'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 3. `images`

Uploaded room photos.

```sql
CREATE TABLE images (
    id TEXT PRIMARY KEY,
    project_id TEXT REFERENCES projects(id),
    file_path TEXT NOT NULL,
    mime_type TEXT,
    width INTEGER,
    height INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 4. `transformations`

Design Studio transformation history.

```sql
CREATE TABLE transformations (
    id TEXT PRIMARY KEY,
    user_id TEXT REFERENCES users(id),
    original_image_id TEXT REFERENCES images(id),
    transformed_image_url TEXT NOT NULL,
    style TEXT,
    prompt TEXT,
    metadata JSONB,  -- Spatial analysis, cost estimate, etc.
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 5. `execution_logs`

Agent execution audit trail.

```sql
CREATE TABLE execution_logs (
    id SERIAL PRIMARY KEY,
    session_id TEXT,
    agent_name TEXT,
    action TEXT,
    data JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_execution_logs_session ON execution_logs(session_id);
CREATE INDEX idx_execution_logs_timestamp ON execution_logs(timestamp DESC);
```

---

## Local Development (SQLite)

### Setup

SQLite database is auto-created on first run:

```powershell
cd backend
$env:DATABASE_URL = "sqlite:///./homerview_ai.db"
python -m uvicorn api.main:app --reload
```

Database file: `backend/homerview_ai.db`

### Migrations

```powershell
# Create migration
python migrate.py create "Add cost_estimate to transformations"

# Run migrations
python migrate.py up

# Rollback
python migrate.py down
```

### View Data

Use DB Browser for SQLite:

```powershell
# Install
winget install DB.Browser.for.SQLite

# Open database
& "C:\Program Files\DB Browser for SQLite\DB Browser for SQLite.exe" homerview_ai.db
```

---

## Production (PostgreSQL)

### Setup

1. **Create PostgreSQL database**:

```sql
CREATE DATABASE homerview_ai;
CREATE USER homerview_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE homerview_ai TO homerview_user;
```

2. **Configure environment**:

```bash
export DATABASE_URL="postgresql://homerview_user:secure_password@localhost:5432/homerview_ai"
```

3. **Run migrations**:

```bash
cd backend
python migrate.py up
```

### Connection Pooling

For production, use connection pooling to handle multiple concurrent requests:

```python
# backend/db_config_postgres.py
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,          # Max 10 connections
    max_overflow=20,       # Allow 20 additional connections
    pool_timeout=30,       # Wait 30s for available connection
    pool_recycle=3600,     # Recycle connections after 1 hour
)
```

### Backup & Restore

**Backup**:

```bash
pg_dump -U homerview_user -F c -b -v -f backup_$(date +%Y%m%d).dump homerview_ai
```

**Restore**:

```bash
pg_restore -U homerview_user -d homerview_ai -v backup_20251213.dump
```

---

## Firestore (ADK Sessions)

### Setup

1. **Enable Firestore in Google Cloud Console**:

   - Navigate to Firestore → Create Database
   - Choose **Native mode**
   - Select region (us-central1)

2. **Configure credentials**:

```powershell
# Set service account key
$env:GOOGLE_APPLICATION_CREDENTIALS = "path\to\service-account-key.json"
```

3. **Initialize in code**:

```python
# backend/adk_config.py
from google.cloud import firestore

db = firestore.Client(project="homerview-ai-project")
```

### Collections

#### `sessions`

ADK workflow sessions.

```typescript
{
  session_id: string,
  user_id: string,
  user_prompt: string,
  project_state: {
    dimensions: {...},
    compliance_results: [...],
    design_artifacts: [...],
    bill_of_materials: [...]
  },
  status: "in_progress" | "awaiting_approval" | "completed",
  created_at: Timestamp,
  updated_at: Timestamp
}
```

#### `approvals`

HITL approval requests.

```typescript
{
  approval_id: string,
  session_id: string,
  user_id: string,
  items: [...],
  total_cost: number,
  status: "pending" | "approved" | "rejected",
  created_at: Timestamp,
  responded_at?: Timestamp
}
```

### Queries

```python
# Get user sessions
sessions = db.collection("sessions") \
    .where("user_id", "==", user_id) \
    .order_by("created_at", direction=firestore.Query.DESCENDING) \
    .limit(20) \
    .stream()

# Get session by ID
session = db.collection("sessions").document(session_id).get()

# Update session state
db.collection("sessions").document(session_id).update({
    "project_state.design_artifacts": new_artifacts,
    "updated_at": firestore.SERVER_TIMESTAMP
})
```

---

## Migration System

### Create Migration

```powershell
python migrate.py create "Add metadata column to transformations"
```

This creates: `backend/database/migrations/YYYYMMDD_HHMMSS_add_metadata_column.py`

```python
"""Add metadata column to transformations"""

def upgrade(connection):
    cursor = connection.cursor()
    cursor.execute("""
        ALTER TABLE transformations
        ADD COLUMN metadata TEXT
    """)
    connection.commit()

def downgrade(connection):
    cursor = connection.cursor()
    cursor.execute("""
        ALTER TABLE transformations
        DROP COLUMN metadata
    """)
    connection.commit()
```

### Run Migrations

```powershell
# Apply all pending migrations
python migrate.py up

# Rollback last migration
python migrate.py down

# Check migration status
python migrate.py status
```

### Migration Best Practices

1. **Always test locally first**: Run on SQLite before PostgreSQL
2. **Make migrations reversible**: Implement both `upgrade()` and `downgrade()`
3. **Backup before production migrations**: `pg_dump` before `migrate.py up`
4. **Use transactions**: Wrap DDL in `BEGIN; ... COMMIT;`
5. **Version control migrations**: Commit migration files to git

---

## Viewing Data

### Execution Logs

View recent agent activity:

```powershell
python view_execution_log.py --session <session_id>
```

Output:

```
2025-12-13 10:30:15 | IntakeVisionAgent | analyze | {"dimensions": {...}}
2025-12-13 10:30:18 | ComplianceLoopAgent | code_check | {"compliant": true}
2025-12-13 10:30:22 | DesignStudioAgent | parallel_start | {"prompt": "..."}
2025-12-13 10:30:28 | DesignStudioAgent | parallel_complete | {"artifacts": 3}
```

### Session Data

View ADK session state:

```powershell
python check_sessions.py --user <user_id>
```

Output:

```
Session: sess_abc123
Status: completed
Created: 2025-12-13 10:30:00
Materials: 12 items, $2,340 CAD
Design Artifacts: 3 images
```

---

## Performance Optimization

### Indexes

Critical indexes for query performance:

```sql
-- Transformations by user
CREATE INDEX idx_transformations_user_id ON transformations(user_id, created_at DESC);

-- Images by project
CREATE INDEX idx_images_project_id ON images(project_id);

-- Execution logs by session
CREATE INDEX idx_execution_logs_session ON execution_logs(session_id, timestamp DESC);

-- Users by email (for auth)
CREATE UNIQUE INDEX idx_users_email ON users(email);
```

### Query Optimization

Use `EXPLAIN ANALYZE` to check query performance:

```sql
EXPLAIN ANALYZE
SELECT t.*, i.file_path
FROM transformations t
JOIN images i ON t.original_image_id = i.id
WHERE t.user_id = 'user_123'
ORDER BY t.created_at DESC
LIMIT 10;
```

Look for:

- **Seq Scan** → Add index
- **High cost** → Simplify query or add indexes
- **Slow execution time** → Optimize joins

---

## Troubleshooting

### Issue: "database is locked" (SQLite)

**Cause**: Multiple processes accessing SQLite concurrently.

**Solution**:

```python
# backend/db_config.py
engine = create_engine(
    "sqlite:///./homerview_ai.db",
    connect_args={"check_same_thread": False, "timeout": 30}
)
```

### Issue: "too many connections" (PostgreSQL)

**Cause**: Connection pool exhausted.

**Solution**:

1. Increase `pool_size` and `max_overflow`
2. Check for connection leaks (unclosed sessions)
3. Increase PostgreSQL `max_connections`:

```sql
ALTER SYSTEM SET max_connections = 200;
SELECT pg_reload_conf();
```

### Issue: Firestore quota exceeded

**Cause**: Too many reads/writes.

**Solution**:

1. Use context caching to reduce Gemini API calls
2. Batch Firestore operations:

```python
batch = db.batch()
for item in items:
    ref = db.collection("sessions").document()
    batch.set(ref, item)
batch.commit()  # Single network call
```

---

## Security

### Best Practices

1. **Never commit credentials**: Use `.env` files (excluded in `.gitignore`)
2. **Use environment variables**: Store `DATABASE_URL`, API keys in env
3. **Restrict database access**: Firewall PostgreSQL to localhost + app servers
4. **Encrypt connections**: Use SSL for PostgreSQL connections
5. **Sanitize inputs**: Use parameterized queries (SQLAlchemy ORM handles this)

### Example: Secure Query

**Bad** (SQL injection risk):

```python
query = f"SELECT * FROM users WHERE email = '{email}'"
cursor.execute(query)
```

**Good** (parameterized):

```python
from sqlalchemy import select
stmt = select(User).where(User.email == email)
result = session.execute(stmt)
```

---

## Maintenance

### Weekly Tasks

- **Backup databases**: Automated `pg_dump` to cloud storage
- **Review execution logs**: Check for agent errors
- **Monitor Firestore usage**: Stay within free tier limits

### Monthly Tasks

- **Vacuum PostgreSQL**: Reclaim space from deleted rows
  ```sql
  VACUUM ANALYZE;
  ```
- **Archive old transformations**: Move to cold storage after 90 days
- **Update indexes**: Rebuild fragmented indexes

---

## Resources

- **SQLite Docs**: https://www.sqlite.org/docs.html
- **PostgreSQL Docs**: https://www.postgresql.org/docs/
- **Firestore Docs**: https://firebase.google.com/docs/firestore
- **SQLAlchemy Docs**: https://docs.sqlalchemy.org/

---

**Last Updated**: December 13, 2025
