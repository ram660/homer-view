# Database Migration Files - Quick Reference

## 📁 File Structure

```
backend/
├── alembic.ini                          # Alembic configuration
├── migrate.py                           # Migration CLI tool (Python)
├── migrate.ps1                          # Migration CLI tool (PowerShell)
├── test_migrations.py                   # Test suite for migrations
├── db_config.py                         # Database connection & Base
│
├── models/
│   ├── project_session_db.py           # ⭐ NEW: SQLAlchemy session model
│   ├── session.py                       # Pydantic session model (unchanged)
│   ├── user.py                          # User, Guide, Transaction models
│   └── diy_guide.py                     # DIY guide Pydantic models
│
├── services/
│   ├── session_manager.py               # ⭐ UPDATED: DB-backed manager
│   ├── activity_tracker.py              # Activity model (for migrations)
│   └── ...
│
├── api/
│   ├── main.py                          # ⭐ UPDATED: Startup with migrations
│   ├── design_router.py                 # Session retrieval endpoints
│   └── ...
│
└── database/
    ├── README.md                        # Migration documentation
    └── migrations/
        ├── env.py                       # Alembic environment config
        ├── script.py.mako               # Migration template
        └── versions/
            └── 20251209_initial_schema.py  # Initial migration
```

## 📄 File Descriptions

### Core Database Files

#### `backend/db_config.py`
- **Purpose**: Database connection and SQLAlchemy setup
- **Key Changes**: Added `use_migrations` parameter to `init_db()`
- **Usage**: Imported by all models and services

#### `backend/models/project_session_db.py` ⭐ NEW
- **Purpose**: SQLAlchemy model for project sessions
- **Schema**: `project_sessions` table with JSON columns
- **Usage**: Used by `SessionManager` for persistence

#### `backend/services/session_manager.py` ⭐ UPDATED
- **Purpose**: Session CRUD operations
- **Key Changes**: Now uses database instead of in-memory dict
- **API**: Same public interface (create, get, update, delete)

#### `backend/api/main.py` ⭐ UPDATED
- **Purpose**: FastAPI app initialization
- **Key Changes**: Startup checks `USE_MIGRATIONS` env var
- **Behavior**: Auto-create (dev) or migrations-only (prod)

### Migration System Files

#### `backend/alembic.ini`
- **Purpose**: Alembic configuration
- **Key Settings**: 
  - Script location: `database/migrations`
  - File template for migration names
  - Logging configuration

#### `backend/database/migrations/env.py`
- **Purpose**: Alembic environment setup
- **Key Features**:
  - Reads `DATABASE_URL` from environment
  - Imports all models for autogenerate
  - Handles SQLite and Postgres differences

#### `backend/database/migrations/script.py.mako`
- **Purpose**: Template for new migration files
- **Usage**: Used by `alembic revision` command

#### `backend/database/migrations/versions/20251209_initial_schema.py`
- **Purpose**: Initial database schema
- **Creates**: All 5 core tables (users, guides, transactions, activity, project_sessions)
- **Revision ID**: `001_initial`

### Tools and Scripts

#### `backend/migrate.py`
- **Purpose**: Python CLI for running migrations
- **Commands**:
  - `upgrade [revision]` - Apply migrations
  - `downgrade [revision]` - Rollback migrations
  - `current` - Show current version
  - `history` - Show migration history
  - `create <message>` - Create new migration

#### `backend/migrate.ps1`
- **Purpose**: PowerShell wrapper for `migrate.py`
- **Usage**: `.\migrate.ps1 upgrade`
- **Features**: Auto-activates venv on Windows

#### `backend/test_migrations.py`
- **Purpose**: Verify migration setup
- **Tests**:
  - Database connection
  - Migration status
  - Table existence
  - Schema correctness
  - CRUD operations

### Documentation Files

#### `backend/database/README.md`
- **Purpose**: Migration commands and workflow
- **Audience**: Developers using migrations day-to-day

#### `backend/DATABASE_SETUP.md`
- **Purpose**: Complete setup guide
- **Audience**: First-time setup and troubleshooting

#### `backend/MIGRATION_CHECKLIST.md`
- **Purpose**: Step-by-step checklists
- **Audience**: Deployment and migration tasks

#### `DEPLOYMENT.md`
- **Purpose**: Production deployment guide
- **Audience**: DevOps and production deployment

#### `DATABASE_MIGRATION_SUMMARY.md`
- **Purpose**: High-level overview
- **Audience**: Understanding the system

---

## 🔄 How Files Work Together

### Development Workflow

```
1. Edit models/project_session_db.py
2. Run: python migrate.py create "description"
   → Reads: models/*.py, db_config.py
   → Uses: database/migrations/env.py, script.py.mako
   → Creates: database/migrations/versions/YYYYMMDD_*.py
3. Run: python migrate.py upgrade
   → Reads: alembic.ini, database/migrations/env.py
   → Executes: database/migrations/versions/*.py
   → Updates: Database schema
4. Run: python test_migrations.py
   → Verifies: Database schema matches models
```

### Production Deployment

```
1. Connect to Cloud SQL
2. Run: python migrate.py upgrade
   → Uses: DATABASE_URL from environment
   → Applies: All pending migrations
3. Deploy code to Cloud Run
   → Sets: USE_MIGRATIONS=true
   → Calls: init_db(use_migrations=True)
   → Skips: Auto-create tables
```

### Session Persistence Flow

```
Frontend → design_router → SessionManager → project_session_db → Database
                                ↓
                          Pydantic session.py (for type safety)
```

---

## 🎯 Quick Commands

```bash
# View migration status
python migrate.py current

# Apply all migrations
python migrate.py upgrade

# Rollback one migration
python migrate.py downgrade

# Create new migration
python migrate.py create "add feature X"

# Test everything
python test_migrations.py
```

---

## 📊 Dependencies

```
alembic.ini
    ↓
database/migrations/env.py
    ↓
    ├── db_config.py (Base, engine)
    ├── models/user.py
    ├── models/project_session_db.py
    └── services/activity_tracker.py
        ↓
    database/migrations/versions/*.py
        ↓
    Database (SQLite/Postgres)
```

---

## 🔍 Finding Things

| I want to... | Look at... |
|--------------|------------|
| Understand the schema | `models/project_session_db.py` |
| Run migrations | `migrate.py` or `migrate.ps1` |
| Create a migration | `python migrate.py create "..."` |
| See migration history | `database/migrations/versions/` |
| Configure Alembic | `alembic.ini` |
| Change DB connection | `db_config.py` or `DATABASE_URL` env var |
| Test the setup | `test_migrations.py` |
| Deploy to production | `DEPLOYMENT.md` |
| Troubleshoot issues | `DATABASE_SETUP.md` → Troubleshooting |

---

**Last Updated**: 2025-12-09

