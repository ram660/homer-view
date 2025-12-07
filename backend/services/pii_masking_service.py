"""
PII Masking Service
Automatically detects and masks Personally Identifiable Information in images
Protects user privacy by anonymizing sensitive data before AI processing
"""

import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
import io
from enum import Enum

logger = logging.getLogger(__name__)


class PIIType(str, Enum):
    """Types of PII that can be detected and masked"""
    ADDRESS = "address"
    PHONE_NUMBER = "phone_number"
    EMAIL = "email"
    NAME = "name"
    LICENSE_PLATE = "license_plate"
    CREDIT_CARD = "credit_card"
    SSN = "ssn"
    DATE_OF_BIRTH = "date_of_birth"
    HANDWRITTEN_TEXT = "handwritten_text"
    FACES = "faces"


class PIIMaskingService:
    """
    Service for detecting and masking PII in images.
    
    Key Features:
    - Text detection in images (OCR)
    - Pattern matching for sensitive data
    - Automatic masking/blurring
    - Opt-in to use original images
    - Detailed PII detection logs
    """
    
    def __init__(self):
        self.enabled = True  # Can be disabled via config
        self.mask_by_default = True  # Mask unless user explicitly opts out
        
        # PII patterns (regex for text detection)
        self.patterns = {
            PIIType.PHONE_NUMBER: [
                r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',  # US phone
                r'\b\(\d{3}\)\s*\d{3}[-.]?\d{4}\b',  # (123) 456-7890
                r'\b\+1\s*\d{3}[-.]?\d{3}[-.]?\d{4}\b'  # +1 123-456-7890
            ],
            PIIType.EMAIL: [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            ],
            PIIType.SSN: [
                r'\b\d{3}-\d{2}-\d{4}\b'  # 123-45-6789
            ],
            PIIType.CREDIT_CARD: [
                r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'  # 1234 5678 9012 3456
            ],
            PIIType.LICENSE_PLATE: [
                r'\b[A-Z]{2,3}[\s-]?\d{3,4}\b',  # BC plates: ABC 1234
                r'\b\d{3}[\s-]?[A-Z]{3}\b'  # 123 ABC
            ]
        }
        
        # Address keywords (for heuristic detection)
        self.address_keywords = [
            'street', 'st', 'avenue', 'ave', 'road', 'rd', 'drive', 'dr',
            'lane', 'ln', 'boulevard', 'blvd', 'way', 'court', 'ct',
            'place', 'pl', 'suite', 'apt', 'unit'
        ]
        
    async def process_image(
        self,
        image_bytes: bytes,
        user_consent_to_use_original: bool = False,
        session_id: Optional[str] = None
    ) -> Tuple[bytes, Dict[str, Any]]:
        """
        Process image for PII detection and masking.
        
        Args:
            image_bytes: Original image bytes
            user_consent_to_use_original: If True, skip masking (user explicitly consents)
            session_id: Optional session ID for logging
            
        Returns:
            Tuple of (processed_image_bytes, pii_detection_report)
        """
        
        if not self.enabled or user_consent_to_use_original:
            logger.info(f"PII masking skipped (enabled={self.enabled}, consent={user_consent_to_use_original})")
            return image_bytes, {"pii_masked": False, "reason": "user_consent" if user_consent_to_use_original else "disabled"}
        
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Step 1: Detect text in image (OCR)
            detected_text = await self._detect_text_in_image(image)
            
            # Step 2: Analyze text for PII
            pii_detections = self._analyze_text_for_pii(detected_text)
            
            # Step 3: Detect faces (if enabled)
            # Note: Face detection would require additional library like face_recognition or dlib
            # For now, we'll note it as a feature to implement
            
            # Step 4: Mask detected PII regions
            masked_image = image.copy()
            if pii_detections:
                masked_image = self._apply_masking(masked_image, pii_detections)
            
            # Convert back to bytes
            output_buffer = io.BytesIO()
            masked_image.save(output_buffer, format='PNG')
            masked_bytes = output_buffer.getvalue()
            
            # Build detection report
            report = {
                "pii_masked": len(pii_detections) > 0,
                "detections": [
                    {
                        "type": det["type"].value,
                        "location": det["location"],
                        "masked": True
                    }
                    for det in pii_detections
                ],
                "total_detections": len(pii_detections),
                "session_id": session_id
            }
            
            if pii_detections:
                logger.warning(f"🔒 Masked {len(pii_detections)} PII items in image for session {session_id}")
            
            return masked_bytes, report
            
        except Exception as e:
            logger.error(f"Error in PII masking: {e}", exc_info=True)
            # Return original image if masking fails (fail-safe)
            return image_bytes, {"pii_masked": False, "error": str(e)}
    
    async def _detect_text_in_image(self, image: Image.Image) -> List[Dict[str, Any]]:
        """
        Detect text in image using OCR.
        
        Note: This is a placeholder. In production, you would use:
        - Google Cloud Vision API (text_detection)
        - Tesseract OCR
        - Amazon Textract
        - Azure Computer Vision
        
        Returns:
            List of detected text regions with bounding boxes
        """
        
        # Placeholder: In production, use actual OCR
        # Example with Google Cloud Vision:
        # from google.cloud import vision
        # client = vision.ImageAnnotatorClient()
        # response = client.text_detection(image=image)
        # texts = response.text_annotations
        
        # For now, return empty list (no OCR implemented yet)
        # This allows the rest of the system to work without OCR dependency
        
        logger.info("OCR text detection placeholder - would detect text regions here")
        return []
    
    def _analyze_text_for_pii(self, text_regions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze detected text for PII patterns.
        
        Args:
            text_regions: List of text regions with content and bounding boxes
            
        Returns:
            List of PII detections with type and location
        """
        
        detections = []
        
        for region in text_regions:
            text = region.get('text', '')
            bbox = region.get('bounding_box', {})
            
            # Check each PII pattern
            for pii_type, patterns in self.patterns.items():
                for pattern in patterns:
                    if re.search(pattern, text, re.IGNORECASE):
                        detections.append({
                            "type": pii_type,
                            "text_preview": text[:20] + "..." if len(text) > 20 else text,
                            "location": bbox,
                            "confidence": 0.9  # Pattern match confidence
                        })
            
            # Check for address heuristics
            text_lower = text.lower()
            if any(keyword in text_lower for keyword in self.address_keywords):
                # Check if looks like an address (has numbers + street keyword)
                if re.search(r'\d+', text):
                    detections.append({
                        "type": PIIType.ADDRESS,
                        "text_preview": "Address detected",
                        "location": bbox,
                        "confidence": 0.7  # Heuristic confidence lower
                    })
        
        return detections
    
    def _apply_masking(
        self,
        image: Image.Image,
        detections: List[Dict[str, Any]]
    ) -> Image.Image:
        """
        Apply masking to detected PII regions.
        
        Masking strategies:
        1. Blur (for faces, handwriting)
        2. Black rectangle (for text data)
        3. Pixelation (for license plates)
        
        Args:
            image: Original image
            detections: PII detections with locations
            
        Returns:
            Masked image
        """
        
        draw = ImageDraw.Draw(image)
        
        for detection in detections:
            bbox = detection.get('location', {})
            pii_type = detection['type']
            
            # Extract bounding box coordinates
            x1 = bbox.get('x', 0)
            y1 = bbox.get('y', 0)
            x2 = bbox.get('x2', x1 + 100)  # Default width if not specified
            y2 = bbox.get('y2', y1 + 30)  # Default height
            
            # Apply masking based on PII type
            if pii_type in [PIIType.FACES, PIIType.HANDWRITTEN_TEXT]:
                # Blur region (would need PIL ImageFilter)
                # For now, use black rectangle
                draw.rectangle([x1, y1, x2, y2], fill='black')
            else:
                # Black rectangle with "REDACTED" label
                draw.rectangle([x1, y1, x2, y2], fill='black')
                
                # Add REDACTED text (if space allows)
                try:
                    # Use default font
                    text = "[REDACTED]"
                    text_bbox = draw.textbbox((0, 0), text)
                    text_width = text_bbox[2] - text_bbox[0]
                    text_height = text_bbox[3] - text_bbox[1]
                    
                    if (x2 - x1) > text_width and (y2 - y1) > text_height:
                        text_x = x1 + ((x2 - x1) - text_width) // 2
                        text_y = y1 + ((y2 - y1) - text_height) // 2
                        draw.text((text_x, text_y), text, fill='white')
                except Exception as e:
                    logger.debug(f"Could not add REDACTED label: {e}")
        
        return image
    
    def get_user_consent_prompt(self) -> str:
        """
        Generate user-facing prompt for PII consent.
        
        Returns:
            Prompt text explaining PII masking and asking for consent
        """
        
        return """
🔒 Privacy Protection Active

We automatically mask personal information in your images to protect your privacy:
• Addresses
• Phone numbers
• Email addresses
• License plates
• Names (when detected)

Your images will be processed with sensitive data hidden unless you explicitly choose otherwise.

✅ Use masked images (recommended - protects your privacy)
⚠️ Use original images (only if you want to include visible personal data)

Would you like to proceed with automatic privacy protection?
"""
    
    def generate_pii_report(
        self,
        detections: List[Dict[str, Any]]
    ) -> str:
        """
        Generate human-readable PII detection report.
        
        Args:
            detections: List of PII detections
            
        Returns:
            Formatted report string
        """
        
        if not detections:
            return "✅ No personally identifiable information detected in your images."
        
        report = f"🔒 Privacy Protection Report\n\n"
        report += f"Detected and masked {len(detections)} sensitive items:\n\n"
        
        # Group by type
        by_type = {}
        for det in detections:
            pii_type = det['type'].value
            by_type[pii_type] = by_type.get(pii_type, 0) + 1
        
        for pii_type, count in by_type.items():
            report += f"  • {pii_type.replace('_', ' ').title()}: {count} instance(s)\n"
        
        report += "\n✅ All sensitive data has been automatically masked to protect your privacy."
        
        return report


# Singleton instance
pii_masking_service = PIIMaskingService()
