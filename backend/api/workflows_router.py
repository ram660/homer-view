"""
Workflows API Router - Dedicated endpoints for specialized workflow mini-apps

Provides standalone endpoints for:
- Buyer Report Generation
- Product Comparison (future)
- Cost Estimation (future)
- Material Quantity Calculator (future)
"""

import logging
import json
from datetime import datetime
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse, Response
from pydantic import BaseModel, Field, HttpUrl
from services.buyer_report_service import buyer_report_service
from services.pdf_generation_service import pdf_service
from services.material_calculator_service import material_calculator_service
from services.product_comparison_service import product_comparison_service
from services.cost_estimator_service_v2 import cost_estimator_service_v2
from services.installation_assessment_service import installation_assessment_service
from api.endpoints.fix_repair_images import router as fix_repair_images_router  # NEW: Step image generation
from api.endpoints.fix_repair_pdf import router as fix_repair_pdf_router  # NEW: PDF export
from services.fix_repair_service import fix_repair_service
from services.space_filler_service import space_filler_service
from services.design_ideas_service import design_ideas_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/workflows", tags=["workflows"])

# Include fix & repair sub-routers
router.include_router(fix_repair_images_router, prefix="/fix-repair", tags=["fix-repair-images"])
router.include_router(fix_repair_pdf_router, tags=["fix-repair-pdf"])


# ============================================================================
# Request/Response Models
# ============================================================================

class BuyerReportRequest(BaseModel):
    """Request model for buyer report generation."""
    product_url: str
    user_preferences: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "product_url": "https://www.homedepot.com/p/Glacier-Bay-Constructor-4-in-Centerset-Double-Handle-Low-Arc-Bathroom-Faucet-in-Polished-Chrome-HD67499W-6401/322116131",
                "user_preferences": "budget-friendly, easy installation"
            }
        }


class BuyerReportResponse(BaseModel):
    """Response model for buyer report."""
    success: bool
    report: Optional[dict] = None
    error: Optional[str] = None


class BuyerReportPDFRequest(BaseModel):
    """Request model for buyer report PDF export."""
    report_data: Dict[str, Any]
    logo_base64: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "report_data": {
                    "product_overview": {
                        "name": "Glacier Bay Constructor Faucet",
                        "brand": "Glacier Bay",
                        "model": "HD67499W-6401",
                        "price_range": "$50-$75"
                    },
                    "design_aesthetics": "Modern polished chrome finish...",
                    "final_recommendation": "Recommended for budget-conscious buyers..."
                },
                "logo_base64": None
            }
        }


# ============================================================================
# Buyer Report Workflow
# ============================================================================

@router.post("/buyer-report", response_model=BuyerReportResponse)
async def generate_buyer_report(request: BuyerReportRequest):
    """
    Generate a comprehensive buyer report for a product.

    This endpoint analyzes a product URL and generates a detailed report covering:
    - Product overview and specifications
    - Design and aesthetics
    - Installation and compatibility
    - Performance and efficiency
    - Durability and materials
    - Certifications and compliance
    - Warranty information
    - User feedback and reviews
    - Comparison with alternatives
    - Final recommendation

    Args:
        request: BuyerReportRequest with product_url and optional user_preferences

    Returns:
        BuyerReportResponse with structured report data

    Example:
        POST /api/v1/workflows/buyer-report
        {
            "product_url": "https://www.homedepot.com/p/...",
            "user_preferences": "budget-friendly, easy installation"
        }
    """
    try:
        logger.info(f"📊 Generating buyer report for: {request.product_url}")

        # Generate the buyer report
        report = await buyer_report_service.generate_buyer_report(
            product_url=request.product_url,
            user_preferences=request.user_preferences
        )

        logger.info(f"✅ Buyer report generated successfully")

        return BuyerReportResponse(
            success=True,
            report=report
        )

    except Exception as e:
        logger.error(f"❌ Buyer report generation failed: {str(e)}", exc_info=True)
        return BuyerReportResponse(
            success=False,
            error=f"Failed to generate buyer report: {str(e)}"
        )


@router.post("/buyer-report/export-pdf")
async def export_buyer_report_pdf(request: BuyerReportPDFRequest):
    """
    Export buyer report as PDF.

    This endpoint takes a generated buyer report and converts it to a
    professional PDF document with:
    - Product overview and specifications
    - AI-generated infographics (if available)
    - All report sections with formatted text
    - Sources and citations
    - HomerView AI branding

    Args:
        request: BuyerReportPDFRequest with report_data and optional logo

    Returns:
        PDF file for download

    Example:
        POST /api/v1/workflows/buyer-report/export-pdf
        {
            "report_data": {...},
            "logo_base64": null
        }
    """
    try:
        # Extract product name for filename
        product_name = request.report_data.get('product_overview', {}).get('name', 'Product')
        logger.info(f"📄 Exporting buyer report PDF for: {product_name}")

        # Generate PDF
        pdf_bytes = pdf_service.generate_buyer_report_pdf(
            report_data=request.report_data,
            logo_base64=request.logo_base64
        )

        # Create safe filename
        safe_filename = product_name.replace(' ', '_').replace('/', '_')[:50]
        filename = f"{safe_filename}_Buyer_Report.pdf"

        logger.info(f"✅ PDF exported successfully: {filename}")

        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type='application/pdf',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Length': str(len(pdf_bytes))
            }
        )

    except Exception as e:
        logger.error(f"❌ PDF export failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"PDF export failed: {str(e)}"
        )


@router.websocket("/buyer-report/ws")
async def buyer_report_ws(websocket: WebSocket):
    """
    WebSocket endpoint to stream buyer report generation progress.

    Client must send JSON message:
      { "action": "start", "product_url": "...", "user_preferences": "..." }

    Server streams progress events:
      { "phase": "product_info|research|synthesis|visuals|complete",
        "status": "in_progress|complete|error",
        "data": {...} }
    """
    from services.websocket_manager import websocket_manager
    import uuid
    
    session_id = str(uuid.uuid4())
    
    try:
        await websocket_manager.connect(websocket, session_id)
        
        # Receive start message
        msg = await websocket.receive_json()
        if not isinstance(msg, dict) or msg.get("action") != "start":
            await websocket_manager.emit_error(
                session_id,
                "initialization",
                "Invalid start message. Send {action: 'start', product_url: '...', user_preferences: '...'}"
            )
            await websocket.close()
            return

        product_url = msg.get("product_url", "")
        user_preferences = msg.get("user_preferences")

        if not product_url:
            await websocket_manager.emit_error(
                session_id,
                "validation",
                "Missing required field: product_url"
            )
            await websocket.close()
            return

        # Create progress callback
        progress_callback = websocket_manager.create_progress_callback(session_id)

        # Run buyer report generation with streaming progress
        logger.info(f"🚀 Starting buyer report via WebSocket for session {session_id}")
        
        report = await buyer_report_service.generate_buyer_report(
            product_url=product_url,
            user_preferences=user_preferences,
            include_infographics=True,
            progress_callback=progress_callback
        )

        # Send final result
        await websocket_manager.emit_final_result(session_id, report)
        
        logger.info(f"✅ Buyer report completed for session {session_id}")

    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected: {session_id}")
    except Exception as e:
        logger.error(f"❌ Buyer report WebSocket error: {e}", exc_info=True)
        try:
            await websocket_manager.emit_error(
                session_id,
                "workflow_error",
                str(e)
            )
        except Exception:
            pass  # Connection might be closed
    finally:
        websocket_manager.disconnect(session_id)
        try:
            await websocket.close()
        except Exception:
            pass


# ============================================================================
# Material Calculator Workflow
# ============================================================================

class MaterialCalculatorRequest(BaseModel):
    """Request model for material calculator."""
    images: List[str] = Field(..., min_items=1, max_items=10, description="1-10 base64-encoded images for multi-angle analysis")
    project_description: str = Field(..., description="User's description of what they want to do")
    room_name: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "images": ["base64_image_1", "base64_image_2"],
                "project_description": "Paint the walls and ceiling",
                "room_name": "Living Room"
            }
        }


class MaterialAnalysisRequest(BaseModel):
    """Request model for step 1: analyze images."""
    images: List[str] = Field(..., min_items=1, max_items=10)
    project_description: str
    room_name: Optional[str] = None


class MaterialCalculationRequest(BaseModel):
    """Request model for step 2: calculate with reviewed data."""
    room_analysis: Dict[str, Any]  # Customer-reviewed analysis
    project_context: Optional[Dict[str, Any]] = None
    project_description: str
    room_name: Optional[str] = None


class MaterialCalculatorResponse(BaseModel):
    """Response model for material calculator."""
    success: bool
    report: Optional[dict] = None
    error: Optional[str] = None


class MaterialCalculatorPDFRequest(BaseModel):
    """Request model for material calculator PDF export."""
    report_data: Dict[str, Any]
    logo_base64: Optional[str] = None



@router.post("/material-calculator/analyze")
async def analyze_room(request: MaterialAnalysisRequest):
    """
    Step 1: Analyze room images and extract measurements for customer review.
    
    Returns room analysis with dimensions, project type, and features
    for customer to review/edit before material calculations.
    """
    try:
        logger.info(f"🔍 Analyzing room: '{request.project_description[:50]}...' ({len(request.images)} images)")
        
        # Decode all base64 images
        import base64
        image_bytes_list = []
        for idx, img_b64 in enumerate(request.images):
            try:
                img_bytes = base64.b64decode(img_b64)
                image_bytes_list.append(img_bytes)
                logger.info(f"  ✓ Image {idx + 1}/{len(request.images)} decoded")
            except Exception as e:
                logger.error(f"  ✗ Failed to decode image {idx + 1}: {e}")
                raise ValueError(f"Invalid base64 image at index {idx}")

        # Analyze images only (no calculations yet)
        analysis = await material_calculator_service.analyze_room_only(
            image_bytes_list=image_bytes_list,
            project_description=request.project_description,
            room_name=request.room_name
        )

        logger.info(f"✅ Room analysis completed")
        return {
            "success": True,
            "analysis": analysis
        }

    except Exception as e:
        logger.error(f"❌ Room analysis failed: {str(e)}")
        return {
            "success": False,
            "analysis": None,
            "error": str(e)
        }


@router.post("/material-calculator/calculate")
async def calculate_with_reviewed_data(request: MaterialCalculationRequest):
    """
    Step 2: Calculate materials using customer-reviewed analysis.
    
    Accepts the reviewed room analysis and confirmed project type,
    then performs material calculations and cost estimation.
    """
    try:
        logger.info(f"🧮 Calculating materials with reviewed data: '{request.project_description[:50]}...'")
        
        # Calculate materials using reviewed analysis
        result = await material_calculator_service.calculate_from_analysis(
            room_analysis=request.room_analysis,
            project_description=request.project_description,
            room_name=request.room_name,
            project_context=request.project_context
        )
        
        logger.info(f"✅ Material calculation completed")
        return {
            "success": True,
            "report": result
        }
        
    except Exception as e:
        logger.error(f"❌ Material calculation failed: {str(e)}")
        return {
            "success": False,
            "report": None,
            "error": str(e)
        }


@router.post("/material-calculator", response_model=MaterialCalculatorResponse)
async def calculate_materials(request: MaterialCalculatorRequest):
    """
    Calculate material quantities needed for a DIY project.

    This endpoint analyzes a room photo and calculates exact quantities of materials
    needed for various project types:
    - paint: Wall and ceiling paint
    - flooring_hardwood: Hardwood flooring
    - flooring_laminate: Laminate flooring
    - tile_floor: Floor tile
    - tile_wall: Wall tile
    - drywall: Drywall sheets
    - wallpaper: Wallpaper rolls

    Args:
        request: MaterialCalculatorRequest with image, project type, and optional room name

    Returns:
        MaterialCalculatorResponse with:
        - room_analysis: Dimensions and measurements
        - material_calculations: Quantities needed
        - shopping_list: Detailed list with quantities
        - cost_estimate: Estimated costs
        - visual_aids: AI-generated diagrams

    Example:
        POST /api/v1/workflows/material-calculator
        {
            "image_base64": "base64_image_data...",
            "project_type": "paint",
            "room_name": "Living Room"
        }
    """
    try:
        logger.info(f"📐 Calculating materials: '{request.project_description[:50]}...' ({len(request.images)} images)")

        # Decode all base64 images
        import base64
        image_bytes_list = []
        for idx, img_b64 in enumerate(request.images):
            try:
                img_bytes = base64.b64decode(img_b64)
                image_bytes_list.append(img_bytes)
                logger.info(f"  ✓ Image {idx + 1}/{len(request.images)} decoded")
            except Exception as e:
                logger.error(f"  ✗ Failed to decode image {idx + 1}: {e}")
                raise ValueError(f"Invalid base64 image at index {idx}")

        # Calculate materials with multi-image support
        report = await material_calculator_service.calculate_materials(
            image_bytes_list=image_bytes_list,  # Pass all images!
            project_description=request.project_description,
            room_name=request.room_name
        )

        logger.info(f"✅ Material calculation completed")

        return MaterialCalculatorResponse(
            success=True,
            report=report
        )

    except Exception as e:
        logger.error(f"❌ Material calculation failed: {str(e)}", exc_info=True)
        return MaterialCalculatorResponse(
            success=False,
            error=f"Failed to calculate materials: {str(e)}"
        )


@router.websocket("/material-calculator/ws")
async def material_calculator_ws(websocket: WebSocket):
    """
    WebSocket endpoint to stream incremental material calculator results.

    Client must send a JSON message to start:
      { "action": "start", "images": [base64...], "project_description": "...", "room_name": "..." }

    Server will stream JSON messages of shape:
      { "phase": "project_context|material_calculations|shopping_list|cost_estimate|visual_aids|complete", 
        "status": "complete|fallback|error|in_progress", 
        "data": {...} }
    """
    from services.websocket_manager import websocket_manager
    import uuid
    
    session_id = str(uuid.uuid4())
    
    try:
        await websocket_manager.connect(websocket, session_id)
        
        # Receive start message
        msg = await websocket.receive_json()
        if not isinstance(msg, dict) or msg.get("action") != "start":
            await websocket_manager.emit_error(
                session_id,
                "initialization",
                "Invalid start message. Send {action: 'start', images: [...], project_description: '...'}"
            )
            await websocket.close()
            return

        images_b64 = msg.get("images", [])
        project_description = msg.get("project_description", "")
        room_name = msg.get("room_name")

        if not images_b64 or not project_description:
            await websocket_manager.emit_error(
                session_id,
                "validation",
                "Missing required fields: images and project_description"
            )
            await websocket.close()
            return

        # Decode base64 images
        import base64
        image_bytes_list = []
        for idx, b64 in enumerate(images_b64):
            try:
                image_bytes_list.append(base64.b64decode(b64))
            except Exception as e:
                logger.error(f"Failed to decode image {idx}: {e}")
                # Continue with valid images

        if not image_bytes_list:
            await websocket_manager.emit_error(
                session_id,
                "image_processing",
                "No valid images could be decoded"
            )
            await websocket.close()
            return

        # Create progress callback
        progress_callback = websocket_manager.create_progress_callback(session_id)

        # Run calculation with streaming progress
        logger.info(f"🚀 Starting material calculation via WebSocket for session {session_id}")
        
        report = await material_calculator_service.calculate_materials(
            image_bytes_list=image_bytes_list,
            project_description=project_description,
            room_name=room_name,
            include_visuals=True,
            progress_callback=progress_callback
        )

        # Send final result
        await websocket_manager.emit_final_result(session_id, report)
        
        logger.info(f"✅ Material calculation completed for session {session_id}")

    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected: {session_id}")
    except Exception as e:
        logger.error(f"❌ WebSocket workflow error: {e}", exc_info=True)
        try:
            await websocket_manager.emit_error(
                session_id,
                "workflow_error",
                str(e)
            )
        except Exception:
            pass  # Connection might be closed
    finally:
        websocket_manager.disconnect(session_id)
        try:
            await websocket.close()
        except Exception:
            pass



@router.post("/material-calculator/export-pdf")
async def export_material_calculator_pdf(request: MaterialCalculatorPDFRequest):
    """
    Export material calculator report as PDF.

    Args:
        request: MaterialCalculatorPDFRequest with report data

    Returns:
        PDF file download
    """
    try:
        room_name = request.report_data.get('room_name', 'Room')
        project_type = request.report_data.get('project_type', 'Project')

        pdf_bytes = pdf_service.generate_material_calculator_pdf(
            report_data=request.report_data,
            logo_base64=request.logo_base64
        )

        safe_filename = f"{room_name}_{project_type}_Materials".replace(' ', '_').replace('/', '_')[:50]
        filename = f"{safe_filename}.pdf"

        return Response(
            content=pdf_bytes,
            media_type='application/pdf',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Length': str(len(pdf_bytes))
            }
        )
    except Exception as e:
        logger.error(f"❌ PDF export failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"PDF export failed: {str(e)}")





# ============================================================================
# Product Comparison Workflow
# ============================================================================

class ProductInput(BaseModel):
    """Input model for a single product."""
    name: str
    url: Optional[str] = None
    image_url: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Moen Arbor Kitchen Faucet",
                "url": "https://www.homedepot.com/p/...",
                "image_url": None
            }
        }


class ProductComparisonRequest(BaseModel):
    """Request model for product comparison."""
    products: list[ProductInput]
    comparison_criteria: Optional[str] = None
    include_visuals: bool = True
    images: Optional[List[str]] = Field(default=None, max_items=10, description="0-10 product images for visual analysis")
    custom_prompt: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional custom instructions (e.g., 'prioritize energy efficiency', 'must have 5-year warranty')"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "products": [
                    {
                        "name": "Moen Arbor Kitchen Faucet",
                        "url": "https://www.homedepot.com/p/..."
                    },
                    {
                        "name": "Delta Leland Kitchen Faucet",
                        "url": "https://www.lowes.com/pd/..."
                    }
                ],
                "comparison_criteria": "best value for quality",
                "include_visuals": True
            }
        }


class ProductComparisonResponse(BaseModel):
    """Response model for product comparison."""
    success: bool
    comparison: Optional[dict] = None
    error: Optional[str] = None


class ProductComparisonPDFRequest(BaseModel):
    """Request model for product comparison PDF export."""
    comparison_data: Dict[str, Any]
    logo_base64: Optional[str] = None


class CostEstimatorRequest(BaseModel):
    """Request model for cost estimation."""
    project_description: str
    image_base64: Optional[str] = None
    images: Optional[List[str]] = None  # Backward/forward compatibility (some clients send an array)
    project_scope: Optional[str] = None  # small/medium/large OR additional scope context
    user_location: Optional[str] = Field(
        None,
        max_length=100,
        description="City, state, province for regional pricing. Defaults to 'Vancouver, BC' if not specified (Canada-focused operations)"
    )
    include_visuals: bool = True
    custom_prompt: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional custom instructions (e.g., 'keep budget under $2000', 'prefer local suppliers')"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "project_description": "Install new hardwood flooring in 12x15 living room",
                "project_scope": "medium",
                "user_location": "Vancouver, BC",
                "include_visuals": True
            }
        }


class CostEstimatorResponse(BaseModel):
    """Response model for cost estimation."""
    success: bool
    report: Optional[dict] = None
    error: Optional[str] = None


class CostEstimatorPDFRequest(BaseModel):
    """Request model for cost estimator PDF export."""
    report_data: Dict[str, Any]
    logo_base64: Optional[str] = None


class InstallationAssessmentRequest(BaseModel):
    """Request model for installation assessment."""
    product_description: str
    image_base64: Optional[str] = None
    user_skill_level: Optional[str] = None  # beginner/intermediate/advanced
    include_visuals: bool = True

    class Config:
        json_schema_extra = {
            "example": {
                "product_description": "Glacier Bay Constructor 4-in Centerset Double Handle Bathroom Faucet in Polished Chrome",
                "user_skill_level": "intermediate",
                "include_visuals": True
            }
        }


class InstallationAssessmentResponse(BaseModel):
    """Response model for installation assessment."""
    success: bool
    report: Optional[dict] = None
    error: Optional[str] = None


class InstallationAssessmentPDFRequest(BaseModel):
    """Request model for installation assessment PDF export."""
    report_data: Dict[str, Any]
    logo_base64: Optional[str] = None


@router.post("/product-comparison", response_model=ProductComparisonResponse)
async def compare_products(request: ProductComparisonRequest):
    """
    Compare 2-3 products side-by-side with comprehensive data.

    Features:
    - Pricing from multiple retailers (Home Depot, Lowe's, Amazon, Walmart, Menards)
    - Customer ratings and review summaries
    - Stock availability across retailers
    - Product specifications and features
    - Side-by-side comparison with AI-powered recommendations
    - AI-generated comparison visuals

    Args:
        request: Product comparison request with 2-3 products

    Returns:
        Comprehensive comparison report with pricing, features, ratings, and AI recommendation
    """
    try:
        logger.info("=" * 80)
        logger.info(f"📊 PRODUCT COMPARISON REQUEST RECEIVED")
        logger.info(f"📊 Number of products: {len(request.products)}")
        product_info = [f"'{p.name}' ({p.url or 'No URL'})" for p in request.products]
        logger.info(f"📊 Products: {product_info}")
        logger.info(f"📊 Comparison criteria: {request.comparison_criteria}")
        logger.info(f"📊 Images: {len(request.images) if request.images else 0}")
        logger.info("=" * 80)

        # Validate product count
        if not 2 <= len(request.products) <= 3:
            raise HTTPException(
                status_code=400,
                detail="Product comparison requires 2-3 products"
            )

        # Decode images if provided
        import base64
        image_bytes_list = []
        if request.images:
            for idx, img_b64 in enumerate(request.images):
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.error(f"  ✗ Failed to decode image {idx + 1}: {e}")
                    raise ValueError(f"Invalid base64 image at index {idx}")

        # Convert Pydantic models to dicts
        products = [product.model_dump() for product in request.products]

        # Generate comparison
        comparison = await product_comparison_service.compare_products(
            products=products,
            comparison_criteria=request.comparison_criteria,
            image_bytes_list=image_bytes_list if image_bytes_list else None,
            include_visuals=request.include_visuals
        )

        logger.info("✅ Product comparison completed successfully")

        return ProductComparisonResponse(
            success=True,
            comparison=comparison
        )

    except ValueError as e:
        logger.error(f"❌ Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Product comparison failed: {str(e)}", exc_info=True)
        return ProductComparisonResponse(
            success=False,
            error=str(e)
        )


@router.post("/product-comparison/export-pdf")
async def export_product_comparison_pdf(request: ProductComparisonPDFRequest):
    """
    Export product comparison as a PDF document.

    Args:
        request: Comparison data and optional logo

    Returns:
        PDF file as downloadable response
    """
    try:
        logger.info("📄 Generating product comparison PDF...")

        # Generate PDF
        pdf_bytes = await pdf_service.generate_product_comparison_pdf(
            comparison_data=request.comparison_data,
            logo_base64=request.logo_base64
        )

        logger.info("✅ Product comparison PDF generated successfully")

        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=product_comparison.pdf"
            }
        )

    except Exception as e:
        logger.error(f"❌ PDF generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )


@router.websocket("/product-comparison/ws")
async def product_comparison_ws(websocket: WebSocket):
    """
    WebSocket endpoint to stream product comparison progress.

    Client must send JSON message:
      { "action": "start", "products": [...], "comparison_criteria": "...", "images": [...] }

    Server streams progress events:
      { "phase": "product_fetching|comparison_analysis|visuals|complete",
        "status": "in_progress|complete|error",
        "data": {...} }
    """
    from services.websocket_manager import websocket_manager
    import uuid
    
    session_id = str(uuid.uuid4())
    
    try:
        await websocket_manager.connect(websocket, session_id)
        
        # Receive start message
        msg = await websocket.receive_json()
        if not isinstance(msg, dict) or msg.get("action") != "start":
            await websocket_manager.emit_error(
                session_id,
                "initialization",
                "Invalid start message. Send {action: 'start', products: [...], comparison_criteria: '...'}"
            )
            await websocket.close()
            return

        products = msg.get("products", [])
        comparison_criteria = msg.get("comparison_criteria")
        images_b64 = msg.get("images", [])

        if not products or len(products) < 2 or len(products) > 3:
            await websocket_manager.emit_error(
                session_id,
                "validation",
                "Must provide 2-3 products for comparison"
            )
            await websocket.close()
            return

        # Decode images if provided
        import base64
        image_bytes_list = []
        for idx, b64 in enumerate(images_b64):
            try:
                image_bytes_list.append(base64.b64decode(b64))
            except Exception as e:
                logger.warning(f"Failed to decode image {idx}: {e}")

        # Create progress callback
        progress_callback = websocket_manager.create_progress_callback(session_id)

        # Run product comparison with streaming progress
        logger.info(f"🚀 Starting product comparison via WebSocket for session {session_id}")
        
        from services.product_comparison_service import product_comparison_service
        comparison = await product_comparison_service.compare_products(
            products=products,
            comparison_criteria=comparison_criteria,
            image_bytes_list=image_bytes_list if image_bytes_list else None,
            include_visuals=True,
            progress_callback=progress_callback
        )

        # Send final result
        await websocket_manager.emit_final_result(session_id, comparison)
        
        logger.info(f"✅ Product comparison completed for session {session_id}")

    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected: {session_id}")
    except Exception as e:
        logger.error(f"❌ Product comparison WebSocket error: {e}", exc_info=True)
        try:
            await websocket_manager.emit_error(
                session_id,
                "workflow_error",
                str(e)
            )
        except Exception:
            pass  # Connection might be closed
    finally:
        websocket_manager.disconnect(session_id)
        try:
            await websocket.close()
        except Exception:
            pass




# ============================================================================
# Cost Estimator Endpoints
# ============================================================================

@router.options("/cost-estimator")
async def cost_estimator_options():
    """Handle CORS preflight for cost estimator"""
    return {"status": "ok"}

@router.post("/cost-estimator", response_model=CostEstimatorResponse)
async def estimate_project_cost(request: CostEstimatorRequest):
    """
    Estimate comprehensive project costs with spatial analysis and tiered pricing.

    Features (V2 RESEARCH-BASED):
    - Computer vision spatial measurement with reference object database
    - Tiered material costs (Budget/Mid-Range/Premium)
    - Regional pricing adjustments (US/Canada)
    - Customer segment detection (DIY/Homeowner/Contractor)
    - Comprehensive hazard detection
    - Material waste factor optimization
    - Labor estimates (DIY time vs professional cost)
    - Tool costs (purchase vs rental options)
    - Permits and inspections
    - Timeline estimation with skill level assessment

    Args:
        request: Cost estimation request with project description, optional images, and location

    Returns:
        Comprehensive cost estimate report with spatial analysis, material takeoff,
        tiered pricing, labor costs, tools, hazards, and location-specific recommendations
    """
    try:
        logger.info("=" * 80)
        logger.info(f"💰 [V2 RESEARCH-BASED] COST ESTIMATION REQUEST")
        logger.info(f"💰 Project: {request.project_description[:100]}")
        logger.info(f"💰 Scope: {request.project_scope}")
        logger.info(f"💰 Location: {request.user_location or 'Not specified (defaulting to Vancouver, BC)'}")
        logger.info(f"💰 Images: {len(request.images) if request.images else (1 if request.image_base64 else 0)}")
        logger.info("=" * 80)

        # Decode image(s) if provided
        import base64
        image_bytes_list = []
        if request.images:
            for idx, img_b64 in enumerate(request.images):
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                    logger.info(f"  ✓ Image {idx + 1} decoded")
                except Exception as e:
                    logger.error(f"  ✗ Failed to decode image {idx + 1}: {e}")
                    raise ValueError(f"Invalid base64 image at index {idx}")
        elif request.image_base64:
            try:
                image_bytes_list.append(base64.b64decode(request.image_base64))
                logger.info("  ✓ Image decoded")
            except Exception as e:
                logger.error(f"  ✗ Failed to decode image: {e}")
                raise ValueError("Invalid base64 image")

        # Estimate costs with V2 research-based service
        report = await cost_estimator_service_v2.estimate_project_cost(
            project_description=request.project_description,
            image_bytes_list=image_bytes_list if image_bytes_list else None,
            project_scope=request.project_scope,
            user_location=request.user_location,
            include_visuals=request.include_visuals,
            custom_prompt=request.custom_prompt
        )

        logger.info("✅ [V2] Cost estimation completed successfully")

        return CostEstimatorResponse(
            success=True,
            report=report
        )

    except ValueError as e:
        logger.error(f"❌ Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Cost estimation failed: {str(e)}", exc_info=True)
        return CostEstimatorResponse(
            success=False,
            error=str(e)
        )


@router.post("/cost-estimator/export-pdf")
async def export_cost_estimator_pdf(request: CostEstimatorPDFRequest):
    """
    Export cost estimate as a PDF document.

    Args:
        request: Cost estimate data and optional logo

    Returns:
        PDF file as downloadable response
    """
    try:
        logger.info("📄 Generating cost estimator PDF...")

        # Generate PDF
        pdf_bytes = await pdf_service.generate_cost_estimator_pdf(
            report_data=request.report_data,
            logo_base64=request.logo_base64
        )

        logger.info("✅ Cost estimator PDF generated successfully")

        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=cost_estimate.pdf"
            }
        )

    except Exception as e:
        logger.error(f"❌ PDF generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )


# ============================================================================
# Installation Assessment Endpoints
# ============================================================================

@router.post("/installation-assessment", response_model=InstallationAssessmentResponse)
async def assess_installation(request: InstallationAssessmentRequest):
    """
    Assess installation difficulty and provide comprehensive guidance.

    Features:
    - Difficulty rating (Easy/Moderate/Hard/Professional Required)
    - Required tools and equipment
    - Required skills and knowledge
    - Safety considerations and warnings
    - Step-by-step installation guide
    - Time estimates by skill level
    - Common mistakes to avoid
    - Pro tips and tricks
    - AI-generated installation diagrams and guides

    Args:
        request: Installation assessment request with product description

    Returns:
        Comprehensive installation assessment with guidance and visual aids
    """
    try:
        logger.info("=" * 80)
        logger.info(f"🔧 INSTALLATION ASSESSMENT REQUEST RECEIVED")
        logger.info(f"🔧 Product: {request.product_description[:100]}")
        logger.info(f"🔧 User skill level: {request.user_skill_level}")
        logger.info(f"🔧 Include visuals: {request.include_visuals}")
        logger.info("=" * 80)

        # Decode image if provided
        image_bytes = None
        if request.image_base64:
            import base64
            image_bytes = base64.b64decode(request.image_base64)

        # Assess installation
        report = await installation_assessment_service.assess_installation(
            product_description=request.product_description,
            image_bytes=image_bytes,
            user_skill_level=request.user_skill_level,
            include_visuals=request.include_visuals
        )

        logger.info("✅ Installation assessment completed successfully")

        return InstallationAssessmentResponse(
            success=True,
            report=report
        )

    except ValueError as e:
        logger.error(f"❌ Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Installation assessment failed: {str(e)}", exc_info=True)
        return InstallationAssessmentResponse(
            success=False,
            error=str(e)
        )


@router.post("/installation-assessment/export-pdf")
async def export_installation_assessment_pdf(request: InstallationAssessmentPDFRequest):
    """
    Export installation assessment as a PDF document.

    Args:
        request: Installation assessment data and optional logo

    Returns:
        PDF file as downloadable response
    """
    try:
        logger.info("📄 Generating installation assessment PDF...")

        # Generate PDF
        pdf_bytes = await pdf_service.generate_installation_assessment_pdf(
            report_data=request.report_data,
            logo_base64=request.logo_base64
        )

        logger.info("✅ Installation assessment PDF generated successfully")

        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=installation_assessment.pdf"
            }
        )

    except Exception as e:
        logger.error(f"❌ PDF generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )


# ============================================================================
# FILL IN SPACE WORKFLOW
# ============================================================================

class FillSpaceRequest(BaseModel):
    """Request model for fill-in-space workflow."""
    space_description: str
    image_base64: Optional[str] = None
    budget_max: Optional[float] = None
    preferences: Optional[str] = None


class FillSpaceResponse(BaseModel):
    """Response model for fill-in-space."""
    success: bool
    result: Optional[dict] = None
    error: Optional[str] = None


@router.post("/fill-space", response_model=FillSpaceResponse)
async def fill_space(request: FillSpaceRequest):
    """Generate space-filling solutions with product shopping lists."""
    try:
        logger.info(f"🏠 Fill space: {request.space_description[:80]}")
        
        image_bytes = None
        if request.image_base64:
            import base64
            image_bytes = base64.b64decode(request.image_base64)
        
        result = await space_filler_service.fill_space(
            space_description=request.space_description,
            image_bytes=image_bytes,
            budget_max=request.budget_max,
            preferences=request.preferences
        )
        
        return FillSpaceResponse(success=True, result=result)
    except Exception as e:
        logger.error(f"❌ Fill space failed: {e}", exc_info=True)
        return FillSpaceResponse(success=False, error=str(e))


# ============================================================================
# DESIGN IDEAS COMPARISON WORKFLOW
# ============================================================================

class DesignIdeasRequest(BaseModel):
    """Request model for design ideas comparison."""
    mode: Optional[str] = "generate"  # "generate" or "compare"
    space_description: str
    image_base64: Optional[str] = None
    budget_range: Optional[Dict[str, float]] = None
    priorities: Optional[List[str]] = None
    diy_capability: Optional[str] = None
    
    # For compare mode
    comparison_type: Optional[str] = Field(default="design", description="Type of comparison: design|material|method|tool|product")  # NEW
    option_images: Optional[List[str]] = None  # 2-4 base64 images for comparison
    option_descriptions: Optional[List[str]] = None  # Labels for each option
    context: Optional[str] = None  # Additional context for comparison



class DesignIdeasResponse(BaseModel):
    """Response model for design ideas."""
    success: bool
    result: Optional[dict] = None
    error: Optional[str] = None


@router.post("/design-ideas", response_model=DesignIdeasResponse)
async def design_ideas(request: DesignIdeasRequest):
    """
    Generate 3-5 design options OR compare existing options.
    
    Mode 'generate': Generate new design concepts with visualizations
    Mode 'compare': Compare 2-4 existing options and recommend best choice
    """
    try:
        mode = request.mode or "generate"
        logger.info(f"🎨 Design ideas ({mode}): {request.space_description[:80]}")
        
        if mode == "compare":
            # Compare existing options
            if not request.option_images or len(request.option_images) < 2:
                raise HTTPException(
                    status_code=400,
                    detail="Compare mode requires at least 2 option images"
                )
            
            # Decode option images
            import base64
            option_images_bytes = []
            for idx, img_b64 in enumerate(request.option_images):
                try:
                    img_bytes = base64.b64decode(img_b64)
                    option_images_bytes.append(img_bytes)
                except Exception as e:
                    logger.error(f"Failed to decode option image {idx+1}: {e}")
                    raise HTTPException(
                        status_code=400,
                        detail=f"Invalid base64 image at index {idx}"
                    )
            
            result = await design_ideas_service.compare_existing_options(
                option_images=option_images_bytes,
                comparison_type=request.comparison_type or "design",  # NEW
                option_descriptions=request.option_descriptions,
                user_priorities=request.priorities,
                context=request.context or request.space_description
            )
            
        else:
            # Generate new design options (existing functionality)
            image_bytes = None
            if request.image_base64:
                import base64
                image_bytes = base64.b64decode(request.image_base64)
            
            result = await design_ideas_service.generate_design_ideas(
                space_description=request.space_description,
                image_bytes=image_bytes,
                budget_range=request.budget_range,
                priorities=request.priorities,
                diy_capability=request.diy_capability
            )
        
        return DesignIdeasResponse(success=True, result=result)
    except Exception as e:
        logger.error(f"❌ Design ideas failed: {e}", exc_info=True)
        return DesignIdeasResponse(success=False, error=str(e))




# ============================================================================
# MULTI-WORKFLOW ROUTING (Phase 3: Compound Question Handling)
# ============================================================================

class WorkflowAnalysisRequest(BaseModel):
    """Request model for compound question analysis."""
    question: str = Field(..., description="User's compound question")
    images: Optional[List[str]] = Field(default=None, max_items=10, description="Optional context images")


class WorkflowAnalysisResponse(BaseModel):
    """Response model for workflow analysis."""
    success: bool
    intents: Optional[List[str]] = None
    suggested_workflows: Optional[List[str]] = None
    execution_plan: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    question_breakdown: Optional[Dict[str, str]] = None
    error: Optional[str] = None


class MultiWorkflowExecutionRequest(BaseModel):
    """Request model for multi-workflow execution."""
    workflow_plan: Dict[str, Any] = Field(..., description="Execution plan from analyze-question")
    shared_context: Dict[str, Any] = Field(..., description="Shared context including question and images")


class MultiWorkflowExecutionResponse(BaseModel):
    """Response model for multi-workflow execution."""
    success: bool
    results: Optional[Dict[str, Any]] = None
    errors: Optional[Dict[str, str]] = None
    workflows_executed: Optional[List[str]] = None


@router.post("/analyze-question", response_model=WorkflowAnalysisResponse)
async def analyze_workflow_question(request: WorkflowAnalysisRequest):
    """
    Analyze compound question and suggest workflows.
    
    Detects intents from compound questions like:
    - "How much will it cost and can I do it myself?"
    - "Is this crack normal? Should I fix it now?"
    - "Which flooring is better and how much do I need?"
    
    Returns suggested workflows and execution plan.
    """
    try:
        logger.info(f"🧭 Analyzing question: {request.question[:80]}")
        
        # Decode images if provided
        image_bytes_list = None
        if request.images:
            import base64
            image_bytes_list = []
            for img_b64 in request.images:
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.warning(f"Failed to decode image: {e}")
        
        from services.workflow_router_service import workflow_router_service
        
        result = await workflow_router_service.analyze_question(
            question=request.question,
            images=image_bytes_list
        )
        
        if "error" in result:
            return WorkflowAnalysisResponse(
                success=False,
                error=result["error"]
            )
        
        return WorkflowAnalysisResponse(
            success=True,
            intents=result.get("intents"),
            suggested_workflows=result.get("suggested_workflows"),
            execution_plan=result.get("execution_plan"),
            confidence=result.get("confidence"),
            question_breakdown=result.get("question_breakdown")
        )
        
    except Exception as e:
        logger.error(f"❌ Question analysis failed: {e}", exc_info=True)
        return WorkflowAnalysisResponse(success=False, error=str(e))


@router.post("/execute-multi-workflow", response_model=MultiWorkflowExecutionResponse)
async def execute_multi_workflow(request: MultiWorkflowExecutionRequest):
    """
    Execute multiple workflows based on analysis.
    
    Takes the execution plan from /analyze-question and runs the workflows.
    """
    try:
        logger.info(f"🚀 Executing multi-workflow plan")
        
        from services.workflow_router_service import workflow_router_service
        
        result = await workflow_router_service.execute_workflows(
            workflow_plan=request.workflow_plan,
            shared_context=request.shared_context
        )
        
        return MultiWorkflowExecutionResponse(
            success=result.get("success", False),
            results=result.get("results"),
            errors=result.get("errors"),
            workflows_executed=result.get("workflows_executed")
        )
        
    except Exception as e:
        logger.error(f"❌ Multi-workflow execution failed: {e}", exc_info=True)
        return MultiWorkflowExecutionResponse(
            success=False,
            errors={"general": str(e)}
        )

@router.post("/design-ideas/export-pdf")
async def export_design_ideas_pdf(result: dict):
    """Export Design Ideas results as PDF."""
    try:
        from services.pdf_export_service import pdf_export_service
        
        logger.info("📄 Exporting Design Ideas as PDF")
        pdf_bytes = pdf_export_service.generate_design_ideas_pdf(result)
        
        # Return PDF as downloadable file
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=design-ideas-{datetime.now().strftime('%Y%m%d-%H%M%S')}.pdf"
            }
        )
    except Exception as e:
        logger.error(f"❌ PDF export failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# FIX/REPAIR WORKFLOW
# ============================================================================

class FixRepairRequest(BaseModel):
    """Request model for fix/repair diagnosis or validation."""
    problem_description: str
    mode: str = Field(default="diagnose", description="Mode: 'diagnose' for full repair report or 'validate' for 'Is This Normal?' assessment")
    images: Optional[List[str]] = Field(default=None, max_items=10, description="0-10 base64-encoded images of the problem")
    problem_category: Optional[str] = None
    urgency: Optional[str] = Field(default=None, description="Urgency level or time duration (e.g., 'hours', 'days', 'weeks')")
    include_visuals: bool = True



class FixRepairResponse(BaseModel):
    """Response model for fix/repair."""
    success: bool
    report: Optional[dict] = None
    error: Optional[str] = None


@router.post("/fix-repair", response_model=FixRepairResponse)
async def fix_repair(request: FixRepairRequest):
    """
    Diagnose problems and generate step-by-step repair guidance OR validate if a condition is normal.
    
    Modes:
    - "diagnose" (default): Full repair report with diagnosis, safety, instructions, parts, costs
    - "validate": "Is This Normal?" assessment with status, severity, safety, timeline
    """
    try:
        mode_str = "🔍 Validation" if request.mode == "validate" else "🔨 Diagnosis"
        logger.info(f"{mode_str}: {request.problem_description[:80]}")
        
        image_bytes_list = None
        if request.images:
            import base64
            image_bytes_list = []
            for img_b64 in request.images:
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.warning(f"Failed to decode image: {e}")
        
        report = await fix_repair_service.generate_fix_report(
            problem_description=request.problem_description,
            image_bytes_list=image_bytes_list,
            problem_category=request.problem_category,
            urgency=request.urgency,
            include_visuals=request.include_visuals,
            mode=request.mode  # NEW: Pass mode parameter
        )
        
        return FixRepairResponse(success=True, report=report)
    except Exception as e:
        logger.error(f"❌ Fix/Repair error: {e}")
        return FixRepairResponse(success=False, error=str(e))


@router.post("/fix-repair/stream")
async def fix_repair_stream(request: FixRepairRequest):
    """
    Stream fix/repair report generation with progressive updates.
    
    Yields:
        SSE events for real-time UI updates
    """
    try:
        logger.info(f"🌊 Streaming Fix/Repair: {request.problem_description[:80]}")
        
        image_bytes_list = None
        if request.images:
            import base64
            image_bytes_list = []
            for img_b64 in request.images:
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.warning(f"Failed to decode image: {e}")

        async def event_stream():
            try:
                # Send start event
                yield f"data: {json.dumps({'type': 'connect', 'status': 'connected'})}\n\n"
                
                async for event in fix_repair_service.generate_fix_report_stream(
                    problem_description=request.problem_description,
                    image_bytes_list=image_bytes_list,
                    problem_category=request.problem_category,
                    urgency=request.urgency,
                    include_visuals=request.include_visuals,
                    mode=request.mode
                ):
                    yield f"data: {json.dumps(event)}\n\n"
                
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                
            except Exception as e:
                logger.error(f"❌ Stream error: {e}", exc_info=True)
                yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
        
        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    except Exception as e:
        logger.error(f"❌ Stream initialization failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ==============================================================================
# Cost Estimator Streaming Endpoint (Phase 2)
# ==============================================================================

class CostEstimatorStreamRequest(BaseModel):
    project_description: str = Field(..., description="Description of the project")
    images: Optional[List[str]] = Field(None, description="Base64 encoded images")
    project_scope: Optional[str] = Field(None, description="Additional scope details")
    user_location: Optional[str] = Field(None, description="User location for regional pricing")
    custom_prompt: Optional[str] = Field(None, description="Custom constraints/preferences")


@router.post("/cost-estimator/stream")
async def cost_estimator_stream(request: CostEstimatorStreamRequest):
    """
    Stream cost estimation with progressive updates.
    
    Yields:
        SSE events for real-time UI updates
    """
    try:
        logger.info(f"🌊 Streaming Cost Estimate: {request.project_description[:80]}")
        
        image_bytes_list = None
        if request.images:
            import base64
            image_bytes_list = []
            for img_b64 in request.images:
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.warning(f"Failed to decode image: {e}")

        async def event_stream():
            try:
                async for event in cost_estimator_service_v2.estimate_project_cost_stream(
                    project_description=request.project_description,
                    image_bytes_list=image_bytes_list,
                    project_scope=request.project_scope,
                    user_location=request.user_location,
                    custom_prompt=request.custom_prompt,
                ):
                    yield f"data: {json.dumps(event)}\n\n"
                
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                
            except Exception as e:
                logger.error(f"❌ Stream error: {e}", exc_info=True)
                yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"
        
        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    except Exception as e:
        logger.error(f"❌ Stream initialization failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

