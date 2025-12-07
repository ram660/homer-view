# PII Masking Service - Implementation Guide

## 🔒 Privacy-First Image Processing

The PII Masking Service automatically protects user privacy by detecting and anonymizing sensitive information in uploaded images before AI processing.

## Key Features

### 1. Automatic Detection

- **Addresses**: Street addresses, suite numbers, postal codes
- **Contact Info**: Phone numbers, email addresses
- **Financial Data**: Credit cards (always masked), SSNs (always masked)
- **Identification**: License plates, names (when detected)
- **OCR Integration**: Text detection in images (configurable provider)

### 2. Privacy-By-Default

- **Automatic masking**: Unless user explicitly opts out
- **High-risk data**: Always masked (credit cards, SSN) even with consent
- **Transparent reporting**: Users see what was detected
- **Consent management**: Explicit opt-in for original images

### 3. Integration Points

#### In DIY Thinking Agent (`diy_thinking_agent.py`)

```python
from services.pii_aware_image_processor import pii_aware_processor

# Before processing images
masked_images, pii_reports = await pii_aware_processor.process_images(
    project_images,
    user_consent_to_use_original=False,  # Default: protect privacy
    session_id=session.id
)

# Use masked_images for AI processing
# Show pii_reports to user for transparency
```

#### In Image Generation Service (`image_generation_service.py`)

```python
from services.pii_masking_service import pii_masking_service

async def generate_with_privacy(self, image_bytes, ...):
    # Mask PII before sending to Gemini
    masked_image, report = await pii_masking_service.process_image(
        image_bytes,
        user_consent_to_use_original=user_opted_out
    )

    # Process masked image
    result = await self.model.generate_content(masked_image)
```

## Configuration

See `backend/models/privacy_config.py` for all options:

```python
class PIIConfig:
    pii_masking_enabled: bool = True
    mask_by_default: bool = True

    # What to mask
    mask_addresses: bool = True
    mask_phone_numbers: bool = True
    mask_emails: bool = True
    mask_credit_cards: bool = True

    # High-risk (always masked)
    always_mask_credit_cards: bool = True
    always_mask_ssn: bool = True

    # OCR provider
    ocr_provider: str = "google_vision"  # or tesseract, azure, aws
    ocr_enabled: bool = False  # Enable after configuring provider
```

## OCR Integration (Optional)

To enable text detection, choose an OCR provider:

### Option 1: Google Cloud Vision API

```python
# In pii_masking_service.py, update _detect_text_in_image:
from google.cloud import vision

client = vision.ImageAnnotatorClient()
response = client.text_detection(image=image)
texts = response.text_annotations

for text in texts[1:]:  # Skip first (full page text)
    vertices = text.bounding_poly.vertices
    text_regions.append({
        'text': text.description,
        'bounding_box': {
            'x': vertices[0].x,
            'y': vertices[0].y,
            'x2': vertices[2].x,
            'y2': vertices[2].y
        }
    })
```

### Option 2: Tesseract OCR

```bash
pip install pytesseract
```

```python
import pytesseract
from PIL import Image

data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
# Parse data for text regions
```

### Option 3: Azure Computer Vision

```python
from azure.cognitiveservices.vision.computervision import ComputerVisionClient

# Similar to Google Vision integration
```

## User Experience Flow

### Recommended UX

1. **First Image Upload**

   ```
   🔒 Privacy Protection Active

   We automatically mask personal information:
   • Addresses
   • Phone numbers
   • Email addresses
   • License plates

   [✓] Protect my privacy (recommended)
   [ ] Use original images

   [Continue]
   ```

2. **After Processing**

   ```
   ✅ Privacy Protection Report

   Masked 3 sensitive items:
   • Address: 1 instance
   • Phone Number: 2 instances

   Your images are safe for AI processing.
   ```

3. **In Generated Guide**
   - Include privacy badge: "🔒 Privacy Protected"
   - Note in metadata: "Images processed with PII masking"

## Security Best Practices

1. **Never Log PII Values**: Only log detection types, not actual values
2. **Don't Store Original Images Long-term**: Delete after processing
3. **Audit Trail**: Keep record of what was masked (not values)
4. **High-Risk Data**: Always mask credit cards/SSN regardless of consent
5. **Fail-Safe**: If masking fails, inform user (don't silently proceed)

## Testing

Run examples:

```bash
python backend/examples_pii_masking.py
```

This will demonstrate:

- Automatic PII masking
- User consent flow
- High-risk data protection
- Integration with DIY agent
- Detection reporting

## Next Steps

1. **Enable OCR**: Choose and configure OCR provider
2. **Frontend Integration**: Add consent UI
3. **Session Management**: Track user consent per session
4. **Audit Logging**: Log PII detections for compliance
5. **Face Detection** (optional): Add face blurring if needed

## Privacy Compliance

This implementation helps comply with:

- GDPR (European Union)
- CCPA (California)
- PIPEDA (Canada)
- General privacy best practices

✅ Ready for production with OCR provider configuration
