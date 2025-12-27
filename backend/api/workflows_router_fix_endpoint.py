        return InstallationAssessmentResponse(
            success=False,
            error=f"Assessment failed: {str(e)}"
        )


# ============================================================================
# Fix/Repair Workflow  
# ============================================================================

class FixRepairRequest(BaseModel):
    """Request model for fix/repair assistance."""
    problem_description: str
    image_base64: Optional[str] = None
    problem_category: Optional[str] = None
    urgency: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "problem_description": "Kitchen faucet dripping constantly",
                "image_base64": None,
                "problem_category": "plumbing",
                "urgency": "can_wait"
            }
        }


class FixRepairResponse(BaseModel):
    """Response model for fix/repair report."""
    success: bool
    report: Optional[dict] = None
    error: Optional[str] = None


@router.post("/fix-repair", response_model=FixRepairResponse)
async def fix_repair(request: FixRepairRequest):
    """
    Generate fix/repair assistance report.

    Provides:
    - Problem diagnosis
    - Safety considerations
    - Step-by-step repair instructions
    - Parts and tools needed with pricing
    - Cost analysis (DIY vs Professional)
    - When to call a professional

    Args:
        request: FixRepairRequest with problem description and optional image

    Returns:
        FixRepairResponse with comprehensive fix report or error
    """
    try:
        logger.info(f"🔧 Generating fix report for: {request.problem_description[:100]}")

        # Convert base64 image if provided
        image_bytes = None
        if request.image_base64:
            import base64
            image_bytes = base64.b64decode(request.image_base64)

        # Generate fix report
        report = await fix_repair_service.generate_fix_report(
            problem_description=request.problem_description,
            image_bytes=image_bytes,
            problem_category=request.problem_category,
            urgency=request.urgency,
            include_visuals=True
        )

        logger.info("✅ Fix report generated successfully")

        return FixRepairResponse(
            success=True,
            report=report
        )

    except Exception as e:
        logger.error(f"❌ Fix report generation failed: {str(e)}", exc_info=True)
        return FixRepairResponse(
            success=False,
            error=f"Failed to generate fix report: {str(e)}"
        )
