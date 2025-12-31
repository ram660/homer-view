"""
API endpoint for Fix & Repair PDF export.
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging

# We'll import the main PDF service which will have the fix_repair method added
from services.pdf_generation_service import pdf_service

logger = logging.getLogger(__name__)

router = APIRouter()


class FixRepairPDFRequest(BaseModel):
    """Request model for fix & repair PDF export."""
    report_data: Dict[str, Any]
    logo_base64: Optional[str] = None


@router.post("/fix-repair/export-pdf")
async def export_fix_repair_pdf(request: FixRepairPDFRequest):
    """
    Export fix & repair report as professional PDF.
    
    Args:
        request: FixRepairPDFRequest with report data
        
    Returns:
        PDF file download
    """
    try:
        problem_type = request.report_data.get('problem_diagnosis', {}).get('problem_type', 'Repair')
        logger.info(f"📄 Exporting fix & repair PDF for: {problem_type}")
        
        # Import PDF generation dependencies
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from io import BytesIO
        import base64
        
        # Create PDF
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        styles = getSampleStyleSheet()
        elements = []
        
        # Cover Page
        elements.append(Spacer(1, 1*inch))
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#2563EB'))
        elements.append(Paragraph("🔧 Fix & Repair Guide", title_style))
        elements.append(Spacer(1, 0.3*inch))
        elements.append(Paragraph(problem_type.title(), styles['Heading2']))
        elements.append(Spacer(1, 0.5*inch))
        
        # Severity badge
        severity = request.report_data.get('problem_diagnosis', {}).get('severity', 'moderate')
        severity_text = f"Severity: {severity.upper()}"
        elements.append(Paragraph(severity_text, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        from datetime import datetime
        timestamp = datetime.now().strftime("%B %d, %Y")
        elements.append(Paragraph(f"Generated: {timestamp}", styles['Normal']))
        elements.append(Paragraph("HomerView.AI - Your AI Home Assistant", styles['Normal']))
        elements.append(PageBreak())
        
        # Problem Diagnosis
        diagnosis = request.report_data.get('problem_diagnosis', {})
        if diagnosis:
            elements.append(Paragraph("🔍 Problem Diagnosis", styles['Heading2']))
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(f"<b>Problem Type:</b> {diagnosis.get('problem_type', 'N/A')}", styles['Normal']))
            elements.append(Paragraph(f"<b>Severity:</b> {diagnosis.get('severity', 'N/A').title()}", styles['Normal']))
            elements.append(Paragraph(f"<b>Safety Level:</b> {diagnosis.get('safety_level', 'N/A').replace('_', ' ').title()}", styles['Normal']))
            if diagnosis.get('likely_cause'):
                elements.append(Spacer(1, 0.1*inch))
                elements.append(Paragraph(f"<b>Likely Cause:</b> {diagnosis['likely_cause']}", styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
        
        # Safety Considerations
        safety = request.report_data.get('safety_considerations', {})
        if safety:
            elements.append(Paragraph("⚠️ Safety First!", styles['Heading2']))
            elements.append(Spacer(1, 0.2*inch))
            
            if safety.get('critical_warnings'):
                elements.append(Paragraph("<b>🛑 CRITICAL WARNINGS:</b>", styles['Normal']))
                for warning in safety['critical_warnings']:
                    elements.append(Paragraph(f"• {warning}", styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
            
            if safety.get('safety_equipment_required'):
                elements.append(Paragraph("<b>Required Safety Equipment:</b>", styles['Normal']))
                for item in safety['safety_equipment_required']:
                    elements.append(Paragraph(f"• {item}", styles['Normal']))
            
            elements.append(Spacer(1, 0.3*inch))
        
        # Repair Instructions
        instructions = request.report_data.get('repair_instructions', {})
        if instructions:
            elements.append(PageBreak())
            elements.append(Paragraph("📝 Step-by-Step Instructions", styles['Heading2']))
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(
                f"<b>Difficulty:</b> {instructions.get('difficulty_level', 'N/A').title()} | "
                f"<b>Time:</b> {instructions.get('estimated_time', 'N/A')}",
                styles['Normal']
            ))
            elements.append(Spacer(1, 0.2*inch))
            
            for step in instructions.get('steps', []):
                elements.append(Paragraph(
                    f"<b>Step {step.get('step_number', '?')}:</b> {step.get('instruction', '')}",
                    styles['Normal']
                ))
                if step.get('safety_note'):
                    elements.append(Paragraph(f"⚠️ <i>{step['safety_note']}</i>", styles['Normal']))
                elements.append(Spacer(1, 0.15*inch))
            
            if instructions.get('common_mistakes'):
                elements.append(Spacer(1, 0.2*inch))
                elements.append(Paragraph("<b>Common Mistakes to Avoid:</b>", styles['Heading3']))
                for mistake in instructions['common_mistakes']:
                    elements.append(Paragraph(f"• {mistake}", styles['Normal']))
            
            if instructions.get('pro_tips'):
                elements.append(Spacer(1, 0.2*inch))
                elements.append(Paragraph("<b>💡 Pro Tips:</b>", styles['Heading3']))
                for tip in instructions['pro_tips']:
                    elements.append(Paragraph(f"• {tip}", styles['Normal']))
        
        # Parts & Tools
        parts_tools = request.report_data.get('parts_and_tools', {})
        if parts_tools:
            elements.append(PageBreak())
            elements.append(Paragraph("🛠️ Parts & Tools Needed", styles['Heading2']))
            elements.append(Spacer(1, 0.2*inch))
            
            if parts_tools.get('required_parts'):
                elements.append(Paragraph("<b>Required Parts:</b>", styles['Normal']))
                for part in parts_tools['required_parts']:
                    elements.append(Paragraph(
                        f"• <b>{part.get('part_name', 'N/A')}</b> (Qty: {part.get('quantity', 'N/A')})",
                        styles['Normal']
                    ))
                elements.append(Spacer(1, 0.2*inch))
            
            if parts_tools.get('required_tools'):
                elements.append(Paragraph("<b>Required Tools:</b>", styles['Normal']))
                for tool in parts_tools['required_tools']:
                    elements.append(Paragraph(f"• {tool.get('tool_name', 'N/A')}", styles['Normal']))
        
        # Cost Analysis
        cost = request.report_data.get('cost_analysis', {})
        if cost:
            elements.append(Spacer(1, 0.3*inch))
            elements.append(Paragraph("💰 Cost Analysis", styles['Heading2']))
            elements.append(Spacer(1, 0.2*inch))
            
            diy_cost = cost.get('diy_cost', {})
            pro_cost = cost.get('professional_cost', {})
            
            elements.append(Paragraph(
                f"<b>DIY Total:</b> ${diy_cost.get('total', 0):.2f}",
                styles['Normal']
            ))
            elements.append(Paragraph(
                f"<b>Professional Total:</b> ${pro_cost.get('total_estimate', 0):.2f}",
                styles['Normal']
            ))
            
            if cost.get('recommendation'):
                elements.append(Spacer(1, 0.1*inch))
                elements.append(Paragraph(f"<b>💡 Recommendation:</b> {cost['recommendation']}", styles['Normal']))
        
        # YouTube Videos
        videos = request.report_data.get('youtube_videos', [])
        if videos:
            elements.append(Spacer(1, 0.3*inch))
            elements.append(Paragraph("📺 Recommended Video Tutorials", styles['Heading2']))
            elements.append(Spacer(1, 0.2*inch))
            
            for video in videos[:5]:
                title = video.get('title', 'Video Tutorial')
                url = video.get('url', '')
                channel = video.get('channel_title', 'Unknown')
                
                elements.append(Paragraph(f"<b>{title}</b>", styles['Normal']))
                elements.append(Paragraph(f"Channel: {channel}", styles['Normal']))
                if url:
                    elements.append(Paragraph(f'<link href="{url}">{url}</link>', styles['Normal']))
                elements.append(Spacer(1, 0.15*inch))
        
        # Build PDF
        doc.build(elements)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        # Create safe filename
        safe_filename = problem_type.replace(' ', '_').replace('/', '_')[:50]
        filename = f"{safe_filename}_Repair_Guide.pdf"
        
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
