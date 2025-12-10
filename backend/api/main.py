"""
FastAPI Main Application - HomeView AI Platform
Multi-agent home damage assessment and contractor discovery system
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize logging with file output for errors
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add file handler for error tracking
import sys
error_file_handler = logging.FileHandler('error_trace.log', mode='w')
error_file_handler.setLevel(logging.ERROR)
error_file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d\n%(message)s\n'
))
logging.getLogger().addHandler(error_file_handler)

# Initialize FastAPI app
app = FastAPI(
    title="HomeView AI API",
    description="AI-powered home damage assessment and contractor discovery",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from .design_router import router as design_router
from .materials_router import router as materials_router
from .chat_router import router as chat_router
from .step_images_router import router as step_images_router
from .auth_router import router as auth_router  # NEW: Auth router
# from .pdf_router import router as pdf_router  # DISABLED: WeasyPrint requires GTK on Windows

app.include_router(auth_router)  # NEW: Include auth first
app.include_router(chat_router)  # NEW: Chat endpoint with ADK
app.include_router(design_router)
app.include_router(materials_router)
app.include_router(step_images_router)
# app.include_router(pdf_router)  # DISABLED: WeasyPrint requires GTK on Windows

# Mount generated images directory
from fastapi.staticfiles import StaticFiles
os.makedirs("generated_images", exist_ok=True)
app.mount("/static", StaticFiles(directory="generated_images"), name="static")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup.

    In development, we auto-create tables for convenience.
    In production (Cloud Run), set USE_MIGRATIONS=true and run
    'python migrate.py upgrade' before deployment.
    """
    from db_config import init_db
    from config import settings

    # Check if we should use migrations (production) or auto-create (dev)
    use_migrations = os.getenv("USE_MIGRATIONS", "false").lower() == "true"

    logger.info("Initializing database...")
    if use_migrations:
        logger.info("Using Alembic migrations (production mode)")
        logger.info("Make sure you've run 'python migrate.py upgrade' before starting!")
    else:
        logger.info("Auto-creating tables (development mode)")

    init_db(use_migrations=use_migrations)
    logger.info("Database initialized")

# Global Exception Handler
from fastapi import Request
import traceback

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler to ensure all errors are logged to console
    with full traceback, even if they occur in background tasks.
    """
    error_msg = f"Unhandled exception: {str(exc)}"
    logger.error(error_msg)
    
    # Print full traceback to stderr to ensure it appears in terminal
    traceback.print_exc()
    
    return JSONResponse(
        status_code=500,
        content={"detail": error_msg, "traceback": traceback.format_exc()}
    )

# Pydantic models
class DamageAnalysisRequest(BaseModel):
    """Request model for damage analysis"""
    user_location: str
    damage_description: Optional[str] = None
    urgency_override: Optional[str] = None


class DamageDetection(BaseModel):
    """Damage detection results from RF-DETR"""
    damage_type: str
    confidence: float
    bounding_box: List[float]
    affected_area_sqm: float
    severity_score: int  # 1-10


class AnalysisResult(BaseModel):
    """Expert analysis from Gemini 3 Pro"""
    severity: str  # LOW, MODERATE, HIGH, CRITICAL
    urgency_score: float  # 1-10
    likely_cause: str
    immediate_risks: List[str]
    recommended_actions: List[str]
    diy_feasible: bool
    professional_required: bool
    estimated_timeline: str
    safety_concerns: List[str]


class CostEstimate(BaseModel):
    """Cost estimation breakdown"""
    labor_cost_min: float
    labor_cost_max: float
    materials_cost_min: float
    materials_cost_max: float
    total_min: float
    total_max: float
    most_likely: float
    breakdown: dict


class Contractor(BaseModel):
    """Contractor information from Grounding Search"""
    name: str
    rating: float
    review_count: int
    phone: str
    address: str
    distance_km: float
    emergency_available: bool
    specialties: List[str]
    license_verified: bool
    grounding_citations: List[str]


class AnalysisResponse(BaseModel):
    """Complete analysis response"""
    analysis_id: str
    damage_detections: List[DamageDetection]
    analysis: AnalysisResult
    cost_estimate: CostEstimate
    contractors: List[Contractor]
    before_after_images: Optional[List[str]] = None
    processing_time_ms: float


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "HomeView AI API"}


# Main analysis endpoint
@app.post("/api/v1/analyze", response_model=AnalysisResponse)
async def analyze_damage(
    files: List[UploadFile] = File(...),
    location: str = None,
    description: Optional[str] = None
):
    """
    Main endpoint for damage analysis using Gemini 3 Pro
    """
    try:
        import time
        from agents.detection_agent import DetectionAgent
        from agents.analysis_agent import AnalysisAgent
        from agents.contractor_agent import ContractorAgent
        from config import settings
        
        start_time = time.time()
        
        logger.info(f"Received {len(files)} images for analysis")
        logger.info(f"Location: {location}")
        
        # Initialize Gemini 3 agents
        detection_agent = DetectionAgent()
        analysis_agent = AnalysisAgent()
        contractor_agent = ContractorAgent(
            project_id=settings.gcp_project_id,
            location=settings.gcp_region
        )
        
        # Process first image
        image_bytes = await files[0].read()
        
        # Step 1: Detect damage with Gemini 3 Pro (thinking_level=low)
        detections, context = await detection_agent.execute(image_bytes)
        
        # Convert to response format
        damage_detections = [
            DamageDetection(
                damage_type=d['damage_type'],
                confidence=d['confidence'],
                bounding_box=d.get('bounding_box', [0, 0, 0, 0]),
                affected_area_sqm=d.get('affected_area_sqm', 1.0),
                severity_score=d['severity_score']
            )
            for d in detections
        ]
        
        # Step 2: Analyze damage with Gemini 3 Pro (thinking_level=high)
        analysis_result_dict = await analysis_agent.execute(image_bytes, detections, context)
        
        analysis_result = AnalysisResult(
            severity=analysis_result_dict['severity'],
            urgency_score=analysis_result_dict['urgency_score'],
            likely_cause=analysis_result_dict['likely_cause'],
            immediate_risks=analysis_result_dict['immediate_risks'],
            recommended_actions=analysis_result_dict['recommended_actions'],
            diy_feasible=analysis_result_dict['diy_feasible'],
            professional_required=analysis_result_dict['professional_required'],
            estimated_timeline=analysis_result_dict['estimated_timeline'],
            safety_concerns=analysis_result_dict['safety_concerns']
        )
        
        # Step 3: Find contractors with Google Search Grounding
        damage_types = [d['damage_type'] for d in detections] if detections else ["general"]
        contractors_data = await contractor_agent.execute(
            damage_type=damage_types[0],
            user_location=location or settings.default_location,
            urgency_score=analysis_result_dict['urgency_score']
        )
        
        # Convert to response format
        contractors = [
            Contractor(
                name=c['name'],
                rating=c['rating'],
                review_count=c['review_count'],
                phone=c['phone'],
                address=c['address'],
                distance_km=c['distance_km'],
                emergency_available=c['emergency_available'],
                specialties=c['specialties'],
                license_verified=c['license_verified'],
                grounding_citations=c.get('grounding_citations', [])
            )
            for c in contractors_data[:5]
        ]
        
        # Mock cost estimate (TODO: implement cost estimation agent)
        cost_estimate = CostEstimate(
            labor_cost_min=500,
            labor_cost_max=1500,
            materials_cost_min=200,
            materials_cost_max=800,
            total_min=700,
            total_max=2300,
            most_likely=1500,
            breakdown={"inspection": "100-200", "repair": "600-2100"}
        )

        response = AnalysisResponse(
            analysis_id=f"analysis_{int(time.time())}",
            damage_detections=damage_detections,
            analysis=analysis_result,
            cost_estimate=cost_estimate,
            contractors=contractors,
            before_after_images=None,
            processing_time_ms=(time.time() - start_time) * 1000
        )
        
        logger.info(f"Analysis complete in {response.processing_time_ms:.0f}ms")
        return response
        
    except Exception as e:
        logger.error(f"Error in analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Get analysis by ID
@app.get("/api/v1/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    """Retrieve previous analysis by ID"""
    # TODO: Implement database retrieval
    return {"message": f"Analysis {analysis_id} retrieval not yet implemented"}


# Contractor search endpoint
@app.post("/api/v1/contractors/search")
async def search_contractors(damage_type: str, location: str):
    """Search for contractors using Google Grounding Search"""
    # TODO: Implement Grounding Search
    return {"message": "Contractor search not yet implemented"}


# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
