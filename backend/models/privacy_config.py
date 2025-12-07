"""
Privacy Configuration
Settings for PII masking and user privacy protection
"""

from pydantic import BaseModel
from typing import List, Optional


class PIIConfig(BaseModel):
    """Configuration for PII masking"""
    
    # Global settings
    pii_masking_enabled: bool = True
    mask_by_default: bool = True  # Mask unless user explicitly opts out
    
    # What to mask
    mask_addresses: bool = True
    mask_phone_numbers: bool = True
    mask_emails: bool = True
    mask_names: bool = True
    mask_license_plates: bool = True
    mask_credit_cards: bool = True
    mask_ssn: bool = True
    mask_faces: bool = False  # Faces optional (requires face detection library)
    
    # OCR provider
    ocr_provider: str = "google_vision"  # Options: google_vision, tesseract, azure, aws
    ocr_enabled: bool = False  # Disabled by default until provider is configured
    
    # Masking strategy
    masking_method: str = "redact"  # Options: redact (black box), blur, pixelate
    
    # User consent
    require_explicit_consent: bool = True  # Always ask before using original images
    consent_expires_after_minutes: int = 60  # User consent valid for 1 hour
    
    # Logging
    log_pii_detections: bool = True  # Log what was detected (not the values)
    store_detection_reports: bool = True  # Save detection reports for audit
    
    # High-risk data (always mask, even with consent)
    always_mask_credit_cards: bool = True
    always_mask_ssn: bool = True


# Default configuration
default_pii_config = PIIConfig()
