"""
Test script to verify Gemini 2.5 Flash Image API integration
"""

from google import genai
from google.genai import types
from config import settings
import sys

def test_api_connection():
    """Test basic API connection and text-to-image generation"""
    print("\n🧪 Testing Gemini 2.5 Flash Image API...")
    print(f"Using API key: {settings.gemini_api_key[:10]}...")
    
    try:
        # Initialize client
        client = genai.Client(api_key=settings.gemini_api_key)
        print("✅ Client initialized")
        
        # Try a simple text-to-image generation
        print("\n🎨 Generating test image: 'A modern kitchen with white cabinets'")
        
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=["A modern kitchen with white cabinets and marble countertops"],
            config=types.GenerateContentConfig(
                response_modalities=['IMAGE'],
                image_config=types.ImageConfig(
                    aspect_ratio="1:1"
                )
            )
        )
        
        # Check response
        print(f"\n📦 Response received with {len(response.parts)} parts")
        
        for i, part in enumerate(response.parts):
            if part.text:
                print(f"  Part {i}: TEXT - {part.text[:100]}...")
            elif part.inline_data:
                print(f"  Part {i}: IMAGE - mime_type={part.inline_data.mime_type}")
                
                # The inline_data.data is already bytes (not base64)
                from PIL import Image
                import io
                
                # Get raw bytes
                image_bytes = part.inline_data.data
                print(f"    📏 Data type: {type(image_bytes)}, size: {len(image_bytes)} bytes")
                
                # If it's a string, it might be base64
                if isinstance(image_bytes, str):
                    import base64
                    image_bytes = base64.b64decode(image_bytes)
                    print(f"    🔄 Decoded from base64: {len(image_bytes)} bytes")
                
                # Convert to PIL Image
                image = Image.open(io.BytesIO(image_bytes))
                print(f"    ✅ Successfully converted to PIL Image: {image.size}")
                
                # Save test image
                image.save("test_generated_image.png")
                print(f"    💾 Saved to test_generated_image.png")
        
        print("\n✅ API test successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_api_connection()
    sys.exit(0 if success else 1)
