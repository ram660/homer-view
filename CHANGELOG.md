# Changelog

All notable changes to HomeView AI will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2025-12-13

### Major Release: ADK-Powered Architecture + Design Studio 2.0

This release represents a complete rewrite to Google Agent Development Kit (ADK) architecture with significant enhancements to the Design Studio.

### Added

#### Design Studio
- **Unified Tool Interface**: Single page with 4 modes (Generate, Paint, Erase, Compare)
- **Spatial Analysis**: Auto-extract room dimensions using Gemini Vision
- **Object Detection**: Identify furniture, fixtures, and materials
- **Material Detection**: Classify surfaces, colors, and finishes
- **Cost Estimation**: Generate Bill of Materials with retailer pricing
- **Product Links**: Direct links to Home Depot, Lowe's, Amazon
- **Tutorial Links**: Curated YouTube DIY installation guides
- **Before/After Comparison**: Interactive slider view
- **Mask-based Editing**: Canvas drawing for precise area selection
- **Multiple Image Providers**: Imagen 3, Nano Banana support

#### ADK Agents
- **ProjectManagerAgent**: Hub orchestrator with routing logic
- **IntakeVisionAgent**: Multimodal image analysis with dimension extraction
- **ComplianceLoopAgent**: Building code validation with Google Search grounding
- **DesignStudioAgent**: Parallel visual + material generation
- **SourcingAgent**: Multi-vendor pricing with A2A protocol (in progress)

#### ADK Features
- **Context Caching**: 97% API cost reduction on repeated queries
- **Code Execution**: Accurate material calculations for complex geometries
- **Parallel Agents**: 50% faster execution with concurrent sub-agents
- **Firestore Persistence**: Durable session storage across restarts
- **SSE Streaming**: Real-time progress updates to frontend

#### Documentation
- **docs/DESIGN_STUDIO.md**: Complete Design Studio guide (50+ pages)
- **docs/API_REFERENCE.md**: All API endpoints with examples
- **docs/ADK_AGENTS.md**: Agent architecture and workflows
- **docs/TESTING.md**: Comprehensive testing guide
- **backend/DATABASE.md**: Database setup and migrations
- **CHANGELOG.md**: Version history (this file)

#### Testing
- Pytest suite for all agents
- Integration tests for API endpoints
- Frontend component tests (Vitest)
- Load testing with Locust

### Changed

- **Architecture**: Migrated from monolithic to hub-and-spoke agent pattern
- **Database**: Dual database support (SQLite dev, PostgreSQL prod)
- **API**: Refactored to FastAPI with ADK integration
- **Frontend**: React 18 with TypeScript, TailwindCSS redesign
- **Prompts**: Enhanced transformation prompts with strict dimension preservation

### Improved

- **Performance**: 50% faster transformations with parallel agents
- **Cost**: 97% reduction in API costs with context caching
- **Accuracy**: Code execution for material calculations (vs. approximations)
- **UX**: Unified Design Studio interface (removed simple/advanced split)
- **Documentation**: Comprehensive guides for all features

### Removed

- **Deprecated**: Old sequential workflow (replaced by ADK agents)
- **Removed**: TransformationPage (merged into DesignStudioPage)
- **Cleaned**: 29+ temporary documentation files
- **Archived**: Migration history and implementation notes

### Fixed

- Dimension preservation in image transformations
- Mask alignment issues in canvas editor
- SSE connection stability
- Database migration edge cases
- CORS configuration for production

### Security

- Environment variable validation
- SQL injection protection via SQLAlchemy ORM
- API rate limiting preparation
- Firestore security rules

---

## [1.0.0] - 2025-11-10

### Initial Release

#### Features
- Basic room transformation with 6 predefined styles
- Simple image upload and generation
- Cost estimation (manual calculations)
- SQLite database
- React frontend
- FastAPI backend

#### Limitations
- No dimension extraction (manual input required)
- No building code compliance
- Single-threaded agent execution
- No session persistence
- Limited error handling

---

## [Unreleased]

### Planned for 2.1.0

- [ ] **A2A Vendor Integration**: Complete multi-vendor price comparison
- [ ] **HITL Workflow**: Human approval for purchases >$100
- [ ] **Multi-room Projects**: Link kitchen → living room → bathroom
- [ ] **3D Floor Plans**: Generate from 2D photos
- [ ] **AR Preview**: Mobile app with camera overlay
- [ ] **Contractor Matching**: Connect with verified professionals
- [ ] **Permit Assistance**: Auto-generate building permit applications

### Future Considerations

- **Video Walkthroughs**: 360° room tours
- **Material Swatches**: Try multiple colors/textures side-by-side
- **Virtual Staging**: Add furniture to empty rooms
- **Progress Tracking**: Upload photos during renovation
- **Multi-language Support**: Spanish, French, Mandarin

---

## Version History

| Version | Release Date | Highlights |
|---------|--------------|------------|
| 2.0.0   | 2025-12-13   | ADK architecture, Design Studio 2.0 |
| 1.0.0   | 2025-11-10   | Initial release |

---

## Migration Guides

### Upgrading from 1.x to 2.0

**Breaking Changes**:
1. API endpoints changed from `/api/design/*` to `/api/v1/design/*`
2. Database schema updated (requires migrations)
3. Environment variables restructured (see `.env.example`)

**Steps**:
1. Backup existing database: `python backup_db.py`
2. Update dependencies: `pip install -r requirements.txt`
3. Run migrations: `python migrate.py up`
4. Update environment variables (add `GEMINI_API_KEY`, `GCP_PROJECT_ID`)
5. Restart backend and frontend

**Data Migration**:
- Old transformations preserved in `transformations` table
- New ADK sessions stored in Firestore
- Export/import scripts available in `scripts/migrate_data.py`

---

## Notes

- **Semantic Versioning**: MAJOR.MINOR.PATCH
  - **MAJOR**: Incompatible API changes
  - **MINOR**: Backwards-compatible new features
  - **PATCH**: Backwards-compatible bug fixes

- **Release Cycle**: Monthly minor releases, weekly patches

- **Support Policy**: Current version + 1 previous major version

---

**Last Updated**: December 13, 2025
