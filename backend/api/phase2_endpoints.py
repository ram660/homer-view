
# ==============================================================================
# Cost Estimator Streaming Endpoint (Phase 2)
# ==============================================================================

@router.post("/cost-estimator/stream")
async def cost_estimator_stream(
    project_description: str = Field(..., description="Description of the project"),
    images: Optional[List[str]] = Field(None, description="Base64 encoded images"),
    project_scope: Optional[str] = Field(None, description="Additional scope details"),
    user_location: Optional[str] = Field(None, description="User location for regional pricing"),
    custom_prompt: Optional[str] = Field(None, description="Custom constraints/preferences"),
):
    """
    Stream cost estimation with progressive updates.
    
    Yields:
        SSE events for real-time UI updates
    """
    try:
        logger.info(f"🌊 Streaming Cost Estimate: {project_description[:80]}")
        
        image_bytes_list = None
        if images:
            import base64
            image_bytes_list = []
            for img_b64 in images:
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.warning(f"Failed to decode image: {e}")

        async def event_stream():
            try:
                async for event in cost_estimator_service_v2.estimate_project_cost_stream(
                    project_description=project_description,
                    image_bytes_list=image_bytes_list,
                    project_scope=project_scope,
                    user_location=user_location,
                    custom_prompt=custom_prompt,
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
# Material Calculator Streaming Endpoint (Phase 2)
# ==============================================================================

@router.post("/material-calculator/stream")
async def material_calculator_stream(
    project_description: str = Field(..., description="Project description"),
    images: Optional[List[str]] = Field(None, description="Base64 encoded images"),
    project_context: Optional[Dict[str, Any]] = Field(None, description="Analyzed project context from step 1"),
):
    """
    Stream material calculation with progressive updates.
    
    This is for Step 2 of the material calculator workflow after user has reviewed dimensions.
    
    Yields:
        SSE events for real-time UI updates
    """
    try:
        logger.info(f"🌊 Streaming Material Calculation: {project_description[:80]}")
        
        image_bytes_list = None
        if images:
            import base64
            image_bytes_list = []
            for img_b64 in images:
                try:
                    image_bytes_list.append(base64.b64decode(img_b64))
                except Exception as e:
                    logger.warning(f"Failed to decode image: {e}")

        async def event_stream():
            try:
                # Note: Material calculator needs streaming method added to service
                # For now, we'll yield a start event and call the regular method
                yield f"data: {json.dumps({'type': 'start', 'message': 'Starting material calculation'})}\n\n"
                
                yield f"data: {json.dumps({'type': 'step_start', 'step': 'material_calculation', 'message': '📐 Calculating quantities needed...', 'percent': 20})}\n\n"
                
                # TODO: Add calculate_materials_stream() method to material_calculator_service
                # For now, call regular method and wrap result
                from services.material_calculator_service import material_calculator_service
                
                result = await material_calculator_service.calculate_materials(
                    project_description=project_description,
                    image_bytes_list=image_bytes_list,
                    project_context=project_context,
                )
                
                yield f"data: {json.dumps({'type': 'step_complete', 'step': 'material_calculation', 'percent': 80})}\n\n"
                
                yield f"data: {json.dumps({'type': 'complete', 'report': result, 'percent': 100})}\n\n"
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
