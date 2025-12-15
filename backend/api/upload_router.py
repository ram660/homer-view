"""
Image Upload Router for ADK Frontend
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import os
import uuid
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["upload"])

# Upload directory
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/images")
async def upload_images(files: List[UploadFile] = File(...)):
    """
    Upload images and return URLs
    """
    try:
        uploaded_urls = []
        
        for file in files:
            # Generate unique filename
            ext = os.path.splitext(file.filename)[1]
            filename = f"{uuid.uuid4()}{ext}"
            filepath = os.path.join(UPLOAD_DIR, filename)
            
            # Save file
            with open(filepath, "wb") as f:
                content = await file.read()
                f.write(content)
            
            # Return URL (relative path for now)
            url = f"/uploads/{filename}"
            uploaded_urls.append(url)
            
            logger.info(f"Uploaded image: {filename}")
        
        return {"urls": uploaded_urls}
        
    except Exception as e:
        logger.error(f"Error uploading images: {e}")
        raise HTTPException(status_code=500, detail=str(e))
