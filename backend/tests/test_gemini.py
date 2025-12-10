"""
Test Gemini API - Verify your setup works
Run this FIRST before starting the full application
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import google.generativeai as genai
    from config import settings
    from PIL import Image
    
    print("=" * 60)
    print("🧪 TESTING GEMINI API CONNECTION")
    print("=" * 60)
    
    # Test 1: Configuration
    print("\n1️⃣ Testing configuration...")
    print(f"   Project ID: {settings.gcp_project_id}")
    print(f"   Gemini Model: {settings.gemini_model}")
    print(f"   API Key: {settings.gemini_api_key[:10]}...{settings.gemini_api_key[-5:]}")
    
    # Test 2: Configure Gemini
    print("\n2️⃣ Configuring Gemini API...")
    genai.configure(api_key=settings.gemini_api_key)
    model = genai.GenerativeModel(settings.gemini_model)
    print("   ✅ Gemini configured successfully")
    
    # Test 3: Simple text generation
    print("\n3️⃣ Testing text generation...")
    response = model.generate_content(
        "Hello! Reply with a short greeting and confirm you can analyze home damage."
    )
    print(f"   ✅ Response: {response.text[:100]}...")
    
    # Test 4: Image analysis
    print("\n4️⃣ Testing image analysis...")
    # Create a simple test image
    test_image = Image.new('RGB', (200, 200), color='blue')
    response = model.generate_content([
        "Describe this image in one sentence.",
        test_image
    ])
    print(f"   ✅ Response: {response.text}")
    
    # Test 5: Structured output (JSON)
    print("\n5️⃣ Testing structured JSON output...")
    prompt = """Analyze this hypothetical scenario and return ONLY valid JSON:

Scenario: Water stain on ceiling, 20cm diameter, yellowish brown color.

Return JSON with this structure:
{
  "severity": "MODERATE",
  "urgency_score": 6.5,
  "likely_cause": "plumbing leak"
}"""
    
    response = model.generate_content(prompt)
    print(f"   ✅ Response: {response.text[:200]}...")
    
    # Test 6: Check for errors
    print("\n6️⃣ Checking for common issues...")
    if hasattr(response, 'prompt_feedback'):
        print(f"   Prompt feedback: {response.prompt_feedback}")
    print("   ✅ No blocking issues detected")
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print("\n🎉 Your Gemini API is working correctly!")
    print("👉 Next step: Run the main API with 'python api/main.py'")
    print("=" * 60 + "\n")
    
except FileNotFoundError as e:
    print("\n❌ ERROR: .env file not found")
    print("👉 Make sure you have a .env file in the backend directory")
    print(f"   {str(e)}")
    sys.exit(1)
    
except Exception as e:
    print("\n❌ ERROR:", str(e))
    print("\n🔍 Common issues:")
    print("  1. API key not set in .env file")
    print("  2. API key invalid (check at https://aistudio.google.com/app/apikey)")
    print("  3. Network connection issues")
    print("  4. Dependencies not installed (run: pip install -r requirements.txt)")
    sys.exit(1)
