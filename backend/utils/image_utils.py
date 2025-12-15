"""
Helper functions for image processing and storage.
"""

import os
import base64
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Directory for storing generated images
GENERATED_IMAGES_DIR = Path("backend/generated_images")
GENERATED_IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def save_generated_image(image_bytes: bytes, session_id: str, image_type: str = "after") -> str:
    """
    Save generated image to disk.
    
    Args:
        image_bytes: Image data
        session_id: Session identifier
        image_type: Type of image (e.g., "after", "inpaint", "variation")
        
    Returns:
        Relative path to saved image
    """
    try:
        filename = f"{session_id}_{image_type}.jpg"
        filepath = GENERATED_IMAGES_DIR / filename
        
        with open(filepath, "wb") as f:
            f.write(image_bytes)
        
        logger.info(f"💾 Saved {image_type} image: {filepath}")
        return str(filepath)
        
    except Exception as e:
        logger.error(f"Failed to save image: {e}")
        return None


def load_generated_image(session_id: str, image_type: str = "after") -> Optional[bytes]:
    """
    Load previously generated image.
    
    Args:
        session_id: Session identifier  
        image_type: Type of image to load
        
    Returns:
        Image bytes or None
    """
    try:
        filename = f"{session_id}_{image_type}.jpg"
        filepath = GENERATED_IMAGES_DIR / filename
        
        if not filepath.exists():
            logger.warning(f"Image not found: {filepath}")
            return None
        
        with open(filepath, "rb") as f:
            return f.read()
            
    except Exception as e:
        logger.error(f"Failed to load image: {e}")
        return None


def image_to_base64(image_bytes: bytes) -> str:
    """Convert image bytes to base64 data URL."""
    b64 = base64.b64encode(image_bytes).decode('utf-8')
    return f"data:image/jpeg;base64,{b64}"


def base64_to_image(data_url: str) -> Optional[bytes]:
    """Convert base64 data URL to image bytes."""
    try:
        if data_url.startswith("data:image"):
            # Strip the data URL prefix
            b64_data = data_url.split(",")[1]
        else:
            b64_data = data_url
        
        return base64.b64decode(b64_data)
        
    except Exception as e:
        logger.error(f"Failed to decode base64: {e}")
        return None
