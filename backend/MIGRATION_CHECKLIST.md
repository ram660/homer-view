# Migration Checklist - Switching to DB-Backed Sessions

Use this checklist when setting up the new database-backed session system.

## ✅ Local Development Setup

### First-Time Setup

- [ ] **Choose your database**

  - [ ] SQLite (easier): `export DATABASE_URL="sqlite:///./homerview_ai.db"`
  - [ ] Postgres (production-like): Start docker-compose and use `postgresql+psycopg2://...`

- [ ] **Run migrations**

  ```bash
  cd backend
  python migrate.py upgrade
  ```

- [ ] **Verify setup**

  ```bash
  python test_migrations.py
  ```

  All tests should pass ✅

- [ ] **Test the app**
  ```bash
  python -m uvicorn api.main:app --reload
  ```
  - [ ] Generate a DIY guide via the UI
  - [ ] Check that `session_id` appears in localStorage
  - [ ] Reload the page - guide should persist
  - [ ] Check database: `sqlite3 homerview_ai.db "SELECT * FROM project_sessions;"`

### Switching from In-Memory to DB

If you were using the old in-memory `SessionManager`:

- [ ] **Backup any important test data** (if needed)
- [ ] **Pull latest code** with DB-backed `SessionManager`
- [ ] **Run migrations** (see above)
- [ ] **Restart backend** - sessions now persist!

---

## ✅ Production Deployment (Cloud Run + Cloud SQL)

### Pre-Deployment

- [ ] **Create Cloud SQL instance**

  ```bash
  gcloud sql instances create homerview-db \
      --database-version=POSTGRES_15 \
      --tier=db-f1-micro \
      --region=us-central1
  ```

- [ ] **Create database and user**

  ```bash
  gcloud sql databases create homerview_ai --instance=homerview-db
  gcloud sql users create homerview --instance=homerview-db --password=SECURE_PASSWORD
  ```

- [ ] **Get connection name**

  ```bash
  gcloud sql instances describe homerview-db --format="value(connectionName)"
  # Save this: PROJECT:REGION:INSTANCE
  ```

- [ ] **Run migrations on Cloud SQL**

  ```bash
  # Option A: Via Cloud SQL Proxy
  ./cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432 &
  export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@localhost:5432/homerview_ai"
  cd backend
  python migrate.py upgrade

  # Option B: From Cloud Shell
  export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@/homerview_ai?host=/cloudsql/PROJECT:REGION:INSTANCE"
  cd backend
  python migrate.py upgrade
  ```

- [ ] **Verify migrations**
  ```bash
  python migrate.py current
  # Should show: 001_initial (head)
  ```

### Deployment

- [ ] **Build and push container**

  ```bash
  cd backend
  docker build -f Dockerfile.prod -t gcr.io/PROJECT/homerview-backend:latest .
  docker push gcr.io/PROJECT/homerview-backend:latest
  ```

- [ ] **Deploy to Cloud Run**

  ```bash
  gcloud run deploy homerview-backend \
      --image gcr.io/PROJECT/homerview-backend:latest \
      --add-cloudsql-instances PROJECT:REGION:INSTANCE \
      --set-env-vars "DATABASE_URL=postgresql+pg8000://homerview:PASSWORD@/homerview_ai?host=/cloudsql/PROJECT:REGION:INSTANCE" \
      --set-env-vars "USE_MIGRATIONS=true" \
      --set-env-vars "GEMINI_API_KEY=..." \
      --region us-central1 \
      --allow-unauthenticated
  ```

- [ ] **Verify deployment**

  ```bash
  # Get service URL
  export BACKEND_URL=$(gcloud run services describe homerview-backend --region=us-central1 --format="value(status.url)")

  # Test health endpoint
  curl $BACKEND_URL/health

  # Check logs for "Database initialized"
  gcloud run services logs read homerview-backend --region=us-central1 --limit=50
  ```

### Post-Deployment

- [ ] **Test session persistence**

  - [ ] Generate a guide via the UI
  - [ ] Note the `session_id`
  - [ ] Call `GET /api/v1/design/sessions/{session_id}` - should return the session
  - [ ] Restart the Cloud Run service
  - [ ] Call the endpoint again - session should still exist ✅

- [ ] **Monitor for errors**
  ```bash
  gcloud run services logs tail homerview-backend --region=us-central1
  ```

---

## ✅ Future Migrations

When you need to change the schema:

### Development

- [ ] **Make model changes** in `models/*.py`
- [ ] **Generate migration**
  ```bash
  cd backend
  python migrate.py create "add user preferences table"
  ```
- [ ] **Review generated file** in `database/migrations/versions/`
- [ ] **Test migration**
  ```bash
  python migrate.py upgrade
  python migrate.py downgrade  # test rollback
  python migrate.py upgrade    # re-apply
  ```
- [ ] **Commit migration file**
  ```bash
  git add database/migrations/versions/*.py
  git commit -m "Add migration: user preferences"
  ```

### Production

- [ ] **Apply migration to Cloud SQL** (before deploying code!)

  ```bash
  # Connect via proxy
  ./cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432 &
  export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@localhost:5432/homerview_ai"

  # Apply migration
  cd backend
  python migrate.py upgrade

  # Verify
  python migrate.py current
  ```

- [ ] **Deploy new code**

  ```bash
  docker build -f Dockerfile.prod -t gcr.io/PROJECT/homerview-backend:latest .
  docker push gcr.io/PROJECT/homerview-backend:latest
  gcloud run deploy homerview-backend --image gcr.io/PROJECT/homerview-backend:latest ...
  ```

- [ ] **Verify in production**
  - [ ] Check logs for errors
  - [ ] Test affected features
  - [ ] Monitor for 24 hours

---

## ✅ Rollback Plan

If something goes wrong:

### Rollback Code

```bash
# Deploy previous container version
gcloud run deploy homerview-backend --image gcr.io/PROJECT/homerview-backend:PREVIOUS_TAG
```

### Rollback Database

```bash
# Connect to Cloud SQL
./cloud_sql_proxy -instances=PROJECT:REGION:INSTANCE=tcp:5432 &
export DATABASE_URL="postgresql+psycopg2://homerview:PASSWORD@localhost:5432/homerview_ai"

# Rollback one migration
cd backend
python migrate.py downgrade

# Or rollback to specific version
python migrate.py downgrade <revision_id>
```

---

## 📚 Reference

- **Setup Guide**: `backend/DATABASE_SETUP.md`
- **Migration Docs**: `backend/database/README.md`
- **Deployment Guide**: `DEPLOYMENT.md`
- **Test Script**: `backend/test_migrations.py`

---

## 🆘 Getting Help

If you encounter issues:

1. **Check logs**: `gcloud run services logs read homerview-backend`
2. **Run tests**: `python test_migrations.py`
3. **Verify DATABASE_URL**: `echo $DATABASE_URL`
4. **Check migration status**: `python migrate.py current`
5. **Review this checklist** - did you skip a step?

Common issues and solutions in `backend/DATABASE_SETUP.md` → Troubleshooting section.
