# Homeowner AI Assistant Guidelines

## Project Documentation

* **[README.md](../README.md)**: Main project overview and quick start
* **[QUICKSTART.md](../QUICKSTART.md)**: 5-minute setup guide
* **[PRODUCT.md](../PRODUCT.md)**: Product vision and principles
* **[ARCHITECTURE.md](../ARCHITECTURE.md)**: System architecture overview
* **[CONTRIBUTING.md](../CONTRIBUTING.md)**: Developer guidelines and conventions
* **[CHANGELOG.md](../CHANGELOG.md)**: Version history and release notes

## Detailed Documentation

* **[docs/README.md](../docs/README.md)**: **📚 Documentation Hub** - Master index of all docs (~600 pages)
* **[docs/DESIGN_STUDIO.md](../docs/DESIGN_STUDIO.md)**: Complete Design Studio guide (features, API, prompts, testing)
* **[docs/API_REFERENCE.md](../docs/API_REFERENCE.md)**: All API endpoints with request/response examples
* **[docs/ADK_AGENTS.md](../docs/ADK_AGENTS.md)**: Agent architecture, workflows, and ADK features
* **[docs/LOCAL_DEVELOPMENT.md](../docs/LOCAL_DEVELOPMENT.md)**: Local development setup and tips
* **[docs/DEPLOYMENT.md](../docs/DEPLOYMENT.md)**: Production deployment guide (Google Cloud Run)
* **[docs/TESTING.md](../docs/TESTING.md)**: Testing strategy, commands, and best practices
* **[docs/DATABASE_SCHEMA.md](../docs/DATABASE_SCHEMA.md)**: Complete database schema reference (8 tables, Firestore)
* **[docs/PROMPT_MANAGEMENT.md](../docs/PROMPT_MANAGEMENT.md)**: Centralized prompt system (20+ prompts)
* **[backend/DATABASE.md](../backend/DATABASE.md)**: Database setup, migrations, and management

## Key Constraints

1. **Design Studio First**: Focus on making the Design Studio the showcase feature
2. **Trust Signals**: Always label estimates as estimates; avoid fabricated SKUs/prices
3. **Actionable Outputs**: Results should include next steps and retailer links
4. **Fast Iteration**: Local dev should be one-command (`.\start.ps1`)
5. **ADK Architecture**: Use pure Google ADK patterns (no custom orchestration)

## Canonical Information

- **Ports**: Backend `8000`, Frontend `3000`
- **Run Commands**: `.\start.ps1` (root) or manual (see QUICKSTART.md)
- **Database**: SQLite (dev), PostgreSQL (prod), Firestore (ADK sessions)
- **AI Models**: Gemini 2.0 Flash (vision), Imagen 3 / Nano Banana (generation)

## When to Update Documentation

Suggest updating these documents if you find incomplete or conflicting information:
- Missing API endpoints → Update **docs/API_REFERENCE.md**
- New agent features → Update **docs/ADK_AGENTS.md**
- Design Studio changes → Update **docs/DESIGN_STUDIO.md**
- Breaking changes → Update **CHANGELOG.md**
- Architecture changes → Update **ARCHITECTURE.md**
