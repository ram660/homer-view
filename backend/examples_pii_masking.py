"""
Example: PII Masking Integration
Demonstrates how to use PII protection in DIY guide generation
"""

import asyncio
from services.pii_aware_image_processor import pii_aware_processor
from services.pii_masking_service import pii_masking_service


async def example_automatic_pii_masking():
    """Example 1: Automatic PII masking (default behavior)"""
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Automatic PII Protection (Default)")
    print("="*60)
    
    # User uploads images of their kitchen
    # Images might contain visible addresses, names, etc.
    # with open("kitchen_photo.jpg", "rb") as f:
    #     image_bytes = f.read()
    
    # For demo
    image_bytes = b"mock_image_data"
    images = [image_bytes]
    
    # Process with automatic masking
    masked_images, reports = await pii_aware_processor.process_images(
        images,
        user_consent_to_use_original=False,  # Default: mask PII
        session_id="demo_session_001"
    )
    
    print(f"\n✓ Processed {len(masked_images)} images")
    print(f"  PII Detection Report:")
    
    summary = pii_aware_processor.get_pii_summary(reports)
    print(f"\n{summary}")
    
    print("\n  Masked images are now safe to send to AI for processing!")


async def example_user_consent_flow():
    """Example 2: User explicitly consents to use original images"""
    
    print("\n" + "="*60)
    print("EXAMPLE 2: User Consent to Use Original Images")
    print("="*60)
    
    # Show consent prompt to user
    consent_prompt = pii_masking_service.get_user_consent_prompt()
    print(f"\n{consent_prompt}")
    
    # User chooses to use original images
    user_choice = "original"  # In real app, this would be user input
    
    if user_choice == "original":
        print("\n⚠️  User chose to use original images (explicit consent)")
        
        image_bytes = b"mock_image"
        masked_images, reports = await pii_aware_processor.process_images(
            [image_bytes],
            user_consent_to_use_original=True,  # User opted out of masking
            session_id="demo_session_002"
        )
        
        print(f"\n✓ Using original images as requested")
        print(f"  Warning: Personal information may be visible in AI-generated results")
    else:
        print("\n🔒 User chose privacy protection (recommended)")


async def example_high_risk_data():
    """Example 3: Always mask high-risk data (credit cards, SSN)"""
    
    print("\n" + "="*60)
    print("EXAMPLE 3: High-Risk Data Always Masked")
    print("="*60)
    
    print("\nScenario: User uploads image of their wallet showing credit card")
    print("Expected behavior: Credit card ALWAYS masked, even with consent\n")
    
    # Even if user consent to use original...
    image_bytes = b"mock_wallet_image"
    masked_images, reports = await pii_aware_processor.process_images(
        [image_bytes],
        user_consent_to_use_original=True,  # User said "use original"
        session_id="demo_session_003"
    )
    
    # Service would still mask credit cards and SSNs (configured in privacy_config.py)
    print("✓ Credit cards and SSNs are ALWAYS masked for security")
    print("  This protects users even if they accidentally consent")


async def example_integration_with_diy_agent():
    """Example 4: Full integration with DIY Thinking Agent"""
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Integration with DIY Guide Generation")
    print("="*60)
    
    print("\nFull workflow:")
    print("1. User uploads kitchen photos")
    print("2. PII is automatically detected and masked")
    print("3. Masked images sent to AI for guide generation")
    print("4. User receives guide without exposing personal data\n")
    
    # Simulated workflow
    user_images = [b"kitchen_1", b"kitchen_2", b"kitchen_3"]
    
    # Step 1: PII Protection
    print("Step 1: Applying PII protection...")
    masked_images, reports = await pii_aware_processor.process_images(
        user_images,
        session_id="kitchen_renovation_123"
    )
    
    summary = pii_aware_processor.get_pii_summary(reports)
    print(f"{summary}\n")
    
    # Step 2: Send to DIY Agent (using masked images)
    print("Step 2: Generating DIY guide with privacy-protected images...")
    print("  → Images are safe: No addresses, phone numbers, or personal data visible")
    print("  → AI processes anonymized images")
    print("  → Generated guide respects user privacy\n")
    
    print("✓ Guide generated successfully with full privacy protection!")


async def example_pii_detection_report():
    """Example 5: Detailed PII detection reporting"""
    
    print("\n" + "="*60)
    print("EXAMPLE 5: PII Detection Report (for transparency)")
    print("="*60)
    
    # Example detection report structure
    mock_report = {
        "pii_masked": True,
        "detections": [
            {
                "type": "address",
                "location": {"x": 100, "y": 200, "x2": 300, "y2": 250},
                "masked": True
            },
            {
                "type": "phone_number",
                "location": {"x": 150, "y": 400, "x2": 280, "y2": 430},
                "masked": True
            },
            {
                "type": "email",
                "location": {"x": 200, "y": 500, "x2": 400, "y2": 530},
                "masked": True
            }
        ],
        "total_detections": 3,
        "session_id": "demo_005"
    }
    
    print("\nTransparency Report:")
    print("="*40)
    print(f"Total PII items detected: {mock_report['total_detections']}")
    print(f"\nDetails:")
    
    for det in mock_report['detections']:
        print(f"  • {det['type'].replace('_', ' ').title()}")
        print(f"    Location: {det['location']}")
        print(f"    Status: {'✓ Masked' if det['masked'] else '✗ Not masked'}")
    
    print(f"\n✓ All sensitive data protected")
    print(f"  Session ID: {mock_report['session_id']}")


async def run_all_examples():
    """Run all PII masking examples"""
    
    print("\n" + "="*60)
    print("PII MASKING SERVICE - USAGE EXAMPLES")
    print("="*60)
    
    await example_automatic_pii_masking()
    await example_user_consent_flow()
    await example_high_risk_data()
    await example_integration_with_diy_agent()
    await example_pii_detection_report()
    
    print("\n" + "="*60)
    print("✓ ALL EXAMPLES COMPLETE")
    print("="*60)
    print("\nPII Masking Service is ready for production use!")
    print("\nKey Features:")
    print("  ✓ Automatic detection and masking")
    print("  ✓ User consent management")
    print("  ✓ Always-mask high-risk data")
    print("  ✓ Transparent reporting")
    print("  ✓ Privacy-by-default")


if __name__ == "__main__":
    asyncio.run(run_all_examples())
