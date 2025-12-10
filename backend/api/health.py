"""
Simple health check endpoint
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "HomeView AI API",
        "version": "1.0.0"
    }
