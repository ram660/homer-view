"""
FastAPI Main Application - HomeView AI (ADK Architecture)

Pure ADK-based renovation planning platform with:
- Google Agent Development Kit (ADK) agents
- Firestore session persistence  
- Server-Sent Events (SSE) streaming
- Human-in-the-Loop (HITL) confirmations
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# FastAPI Application
# ============================================================================

app = FastAPI(
    title="HomeView AI - ADK Platform",
    description="AI-powered renovation planning with Google Agent Development Kit",
    version="2.0.0-adk",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware (configure for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Include Routers
# ============================================================================

from api.auth_router import router as auth_router  # Authentication
from api.adk_router import router as adk_router
from api.upload_router import router as upload_router
from api.guide_router import router as guide_router
from api.image_router import router as image_router
from api.plumbing_router import router as plumbing_router  # NEW: Plumbing chatbot
from api.chat_router import router as chat_router  # NEW: Chat with AI agents
from api.project_router import router as project_router  # NEW: Project management
from api.design_router import router as design_router  # NEW: Design, contractors, community
from api.gallery_router import router as gallery_router  # NEW: Gallery/creations
from api.unified_project_plan import router as unified_router  # NEW: Unified Intelligence System
from api.studio_router import router as studio_router  # NEW: Studio workflows (staging, unstaging, etc.)
from api.sourcing_router import router as sourcing_router  # NEW: Smart Sourcing (Gemini URL context)
from api.workflows_router import router as workflows_router  # NEW: Specialized workflow mini-apps

app.include_router(auth_router)  # Authentication (already has /api/auth prefix)
app.include_router(adk_router, prefix="/api/v1")
app.include_router(upload_router, prefix="/api/v1")
app.include_router(guide_router, prefix="/api/v1", tags=["guide"])  # DIY Guide generation
app.include_router(image_router)  # Image generation endpoints (already has /api/v1 prefix)
app.include_router(plumbing_router, prefix="/api/v1")  # NEW: Plumbing diagnostic chatbot
app.include_router(chat_router, prefix="/api/v1")  # NEW: AI Chat service
app.include_router(project_router, prefix="/api/v1")  # NEW: Project management
app.include_router(design_router, prefix="/api/v1")  # NEW: Design & Community
app.include_router(gallery_router)  # NEW: Gallery (already has /api/v1 prefix)
app.include_router(unified_router, prefix="/api/v1")  # NEW: Unified Intelligence System
app.include_router(studio_router)  # NEW: Studio workflows (already has /api/v1 prefix)
app.include_router(sourcing_router)  # NEW: Smart Sourcing (already has /api/v1 prefix)
app.include_router(workflows_router)  # NEW: Workflows (already has /api/v1 prefix)

logger.info("✅ Auth router registered at /api/auth")
logger.info("✅ ADK router registered at /api/v1/adk")
logger.info("✅ Upload router registered at /api/v1/upload")
logger.info("✅ Compatibility router registered at /api/v1")
logger.info("✅ Image router registered")
logger.info("✅ Plumbing router registered at /api/v1/plumbing")  # NEW
logger.info("✅ Chat router registered at /api/v1/chat")  # NEW
logger.info("✅ Project router registered at /api/v1/projects")  # NEW
logger.info("✅ Design router registered at /api/v1/design, /api/v1/contractors, /api/v1/community")  # NEW
logger.info("✅ Gallery router registered at /api/v1/gallery")  # NEW
logger.info("✅ Unified Intelligence router registered at /api/v1/unified")  # NEW
logger.info("✅ Studio router registered at /api/v1/studio")  # NEW
logger.info("✅ Smart Sourcing router registered at /api/v1/sourcing")  # NEW
logger.info("✅ Workflows router registered at /api/v1/workflows")  # NEW


# ============================================================================
# Database Initialization
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Initialize database and ADK services on startup.
    
    In development: Auto-create tables
    In production: Use Alembic migrations (set USE_MIGRATIONS=true)
    """
    from db_config import init_db
    
    use_migrations = os.getenv("USE_MIGRATIONS", "false").lower() == "true"
    
    logger.info("🚀 Initializing HomeView AI (ADK Architecture)...")
    
    if use_migrations:
        logger.info("Using Alembic migrations (production mode)")
        logger.info("Ensure 'python migrate.py upgrade' was run before starting")
    else:
        logger.info("Auto-creating tables (development mode)")
    
    init_db(use_migrations=use_migrations)
    logger.info("✅ Database initialized")
    
    # Initialize ADK services
    logger.info("✅ ADK services ready")
    logger.info("📡 Firestore session persistence: ENABLED")
    logger.info("💰 Context caching: ENABLED")
    logger.info("🔍 Google Search grounding: ENABLED")
    logger.info("🧮 Code execution: ENABLED")
    logger.info("🤝 A2A vendor network: ENABLED")

# ============================================================================
# Global Exception Handler
# ============================================================================

from fastapi import Request
import traceback

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler with full traceback logging.
    """
    error_msg = f"Unhandled exception: {str(exc)}"
    logger.error(error_msg)
    traceback.print_exc()
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": error_msg,
            "error_type": type(exc).__name__
        }
    )

# ============================================================================
# Health Check
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint for load balancers"""
    return {
        "status": "healthy",
        "service": "HomeView AI - ADK Platform",
        "version": "2.0.0-adk",
        "features": {
            "adk_agents": True,
            "firestore_sessions": True,
            "context_caching": True,
            "google_search_grounding": True,
            "code_execution": True,
            "a2a_vendor_network": True,
            "hitl_confirmations": True
        }
    }

@app.get("/")
async def root():
    """API root with links to documentation"""
    return {
        "message": "Welcome to HomeView AI - ADK Platform",
        "version": "2.0.0-adk",
        "docs": "/api/docs",
        "health": "/health",
        "adk_endpoints": {
            "start_guide": "POST /api/v1/adk/guide/start",
            "get_session": "GET /api/v1/adk/sessions/{session_id}",
            "confirm_hitl": "POST /api/v1/adk/sessions/{session_id}/confirm",
            "list_sessions": "GET /api/v1/adk/sessions/user/{user_id}"
        }
    }

# ============================================================================
# Run Application
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8000"))
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,  # Disable in production
        log_level="info"
    )
