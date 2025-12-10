"""
API Router - Material Pricing Endpoints
Real-time pricing lookup for DIY materials
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import List, Optional
import logging

from services.price_lookup_service import price_lookup_service

router = APIRouter(prefix="/api/v1/materials", tags=["materials"])
logger = logging.getLogger(__name__)


class PriceLookupRequest(BaseModel):
    """Request to look up material pricing"""
    material_name: str
    quantity: str = ""
    location: str = "Vancouver, BC"


class BatchPriceLookupRequest(BaseModel):
    """Batch price lookup for multiple materials"""
    materials: List[dict]  # List of {item, quantity}
    location: str = "Vancouver, BC"


@router.post("/lookup-price")
async def lookup_material_price(request: PriceLookupRequest):
    """
    Look up real-time price for a single material.
    
    Returns pricing from Home Depot, Rona, and Lowe's Canada.
    """
    try:
        logger.info(f"💰 Price lookup: {request.material_name}")
        
        result = await price_lookup_service.lookup_material_price(
            material_name=request.material_name,
            quantity=request.quantity,
            location=request.location
        )
        
        return result.dict()
        
    except Exception as e:
        logger.error(f"Price lookup failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch-lookup-price")
async def batch_lookup_prices(request: BatchPriceLookupRequest):
    """
    Look up real-time prices for multiple materials concurrently.
    
    More efficient than individual lookups.
    """
    try:
        logger.info(f"💰 Batch price lookup: {len(request.materials)} materials")
        
        results = await price_lookup_service.batch_lookup_prices(
            materials=request.materials,
            location=request.location
        )
        
        return {
            "results": [r.dict() for r in results],
            "total_materials": len(request.materials),
            "successful_lookups": len(results)
        }
        
    except Exception as e:
        logger.error(f"Batch price lookup failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
