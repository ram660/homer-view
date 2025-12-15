# Contributing

## Repo conventions

- Backend code lives in `backend/`.
- Frontend code lives in `frontend/` (canonical).
- Keep API contracts stable between `backend/api/*` and `frontend/src/types/*`.

## Local development

```powershell
# Terminal 1
cd backend
$env:PYTHONPATH = (Get-Location).Path
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

```powershell
# Terminal 2
cd frontend
npm install
npm run dev
```

## Tests

```powershell
cd backend
python -m pytest -q
```

```powershell
cd frontend
npm run build
```

## Documentation

All code changes should include documentation updates:

* **API changes**: Update `docs/API_REFERENCE.md`
* **Agent changes**: Update `docs/ADK_AGENTS.md`
* **Prompt changes**: Update `docs/PROMPT_MANAGEMENT.md`
* **Database changes**: Update `docs/DATABASE_SCHEMA.md`
* **New features**: Update `CHANGELOG.md`
* **Breaking changes**: Update migration guides

See **[docs/README.md](docs/README.md)** for complete documentation structure.
