"""
PDF Generation API Router
Endpoint for generating professional PDF guides
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging
import base64

from services.pdf_generation_service import pdf_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/pdf", tags=["pdf"])


class PDFGenerationRequest(BaseModel):
    """Request to generate a PDF from guide data"""
    guide_data: Dict[str, Any]
    logo_base64: Optional[str] = None


@router.post("/generate-guide")
async def generate_pdf_guide(request: PDFGenerationRequest):
    """
    Generate a professional PDF from DIY guide data
    
    Returns PDF file for download
    """
    try:
        logger.info(f"Generating PDF for guide: {request.guide_data.get('title', 'Untitled')}")
        
        # Get logo from request or use default path
        logo_base64 = request.logo_base64
        if not logo_base64:
            # Try to load logo from frontend assets
            try:
                import os
                logo_path = os.path.join(os.path.dirname(__file__), '../../frontend/public/assets/homerview-logo.png')
                if os.path.exists(logo_path):
                    with open(logo_path, 'rb') as f:
                        logo_base64 = base64.b64encode(f.read()).decode('utf-8')
            except Exception as e:
                logger.warning(f"Could not load logo: {e}")
        
        # Generate PDF
        pdf_bytes = pdf_service.generate_guide_pdf(
            guide_data=request.guide_data,
            logo_base64=logo_base64
        )
        
        # Create filename from guide title
        title = request.guide_data.get('title', 'DIY_Guide')
        filename = f"{title.replace(' ', '_')}_HomerViewAI.pdf"
        
        logger.info(f"PDF generated successfully: {filename} ({len(pdf_bytes)} bytes)")
        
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
        logger.error(f"PDF generation failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )
