# Architecture

## High-level

- `frontend/` (Vite + React) calls the backend via `/api/*` (Vite proxy to `http://localhost:8000`).
- `backend/` (FastAPI) provides:
  - ADK-based agent workflows
  - Design Studio endpoints (image transform + metadata)
  - Services for cost estimation, YouTube links, and product search links

## Backend layout

- `backend/api/`: FastAPI routers + `api.main`
- `backend/adk_agents/`: agent implementations
- `backend/services/`: external integrations + domain services
- `backend/tests/`: pytest suite

## Frontend layout

- `frontend/src/pages/DesignStudioPage.tsx`: main Design Studio page
- `frontend/src/types/index.ts`: shared UI types for transform metadata, cost analysis, links

## Ports

- Backend: `8000`
- Frontend: `3000`

## Important constraints

- Don’t present invented products/prices as factual; when in doubt, return search links and estimated ranges.
