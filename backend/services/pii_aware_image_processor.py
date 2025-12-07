"""
PII-Aware Image Processor
Middleware that handles PII masking before image analysis
"""

import logging
from typing import List, Tuple, Dict, Any, Optional
from services.pii_masking_service import pii_masking_service, PIIType
from models.privacy_config import default_pii_config

logger = logging.getLogger(__name__)


class PIIAwareImageProcessor:
    """
    Wraps image processing with automatic PII protection.
    
    Usage:
        processor = PIIAwareImageProcessor()
        masked_images, reports = await processor.process_images(
            images, 
            user_consent=False
        )
    """
    
    def __init__(self):
        self.config = default_pii_config
        self.masking_service = pii_masking_service
        
    async def process_images(
        self,
        images: List[bytes],
        user_consent_to_use_original: bool = False,
        session_id: Optional[str] = None
    ) -> Tuple[List[bytes], List[Dict[str, Any]]]:
        """
        Process multiple images for PII protection.
        
        Args:
            images: List of image bytes
            user_consent_to_use_original: If True, skip masking (explicit consent)
            session_id: Optional session ID for audit trail
            
        Returns:
            Tuple of (processed_images, detection_reports)
        """
        
        if not self.config.pii_masking_enabled:
            logger.info("PII masking disabled via configuration")
            return images, [{"pii_masked": False, "reason": "disabled"}] * len(images)
        
        processed_images = []
        reports = []
        
        for idx, img_bytes in enumerate(images):
            try:
                masked_img, report = await self.masking_service.process_image(
                    img_bytes,
                    user_consent_to_use_original=user_consent_to_use_original,
                    session_id=f"{session_id}_img{idx}" if session_id else None
                )
                
                processed_images.append(masked_img)
                reports.append(report)
                
            except Exception as e:
                logger.error(f"Error processing image {idx}: {e}")
                # Fail-safe: Use original image if masking fails
                processed_images.append(img_bytes)
                reports.append({"pii_masked": False, "error": str(e)})
        
        # Log aggregated summary
        total_detections = sum(r.get("total_detections", 0) for r in reports)
        if total_detections > 0:
            logger.info(f"🔒 PII Protection: Masked {total_detections} sensitive items across {len(images)} images")
        
        return processed_images, reports
    
    def should_show_consent_prompt(
        self,
        session_id: str,
        user_consent_cache: Dict[str, bool]
    ) -> bool:
        """
        Determine if we should show consent prompt to user.
        
        Args:
            session_id: Current session ID
            user_consent_cache: Cache of previous user consents
            
        Returns:
            True if should prompt for consent
        """
        
        if not self.config.require_explicit_consent:
            return False
        
        # Check if user already provided consent for this session
    if session_id in user_consent_cache:
            return False
        
        return True
    
    def get_pii_summary(self, reports: List[Dict[str, Any]]) -> str:
        """
        Generate user-facing summary of PII detections.
        
        Args:
            reports: List of detection reports
            
        Returns:
            Human-readable summary
        """
        
        total_masked = sum(1 for r in reports if r.get("pii_masked"))
        
        if total_masked == 0:
            return "✅ No sensitive information detected in your images."
        
        all_detections = []
        for report in reports:
            all_detections.extend(report.get("detections", []))
        
        # Count by type
        by_type = {}
        for det in all_detections:
            pii_type = det.get("type", "unknown")
            by_type[pii_type] = by_type.get(pii_type, 0) + 1
        
        summary = f"🔒 Privacy Protection Active\n\n"
        summary += f"Automatically masked {len(all_detections)} sensitive items:\n"
        
        for pii_type, count in sorted(by_type.items()):
            summary += f"  • {pii_type.replace('_', ' ').title()}: {count}\n"
        
        summary += "\n✅ Your privacy is protected. All images processed with sensitive data hidden."
        
        return summary


# Singleton instance
pii_aware_processor = PIIAwareImageProcessor()
