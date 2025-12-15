"""
Quick test to verify structured output configuration.
This matches the EXACT pattern from official Google documentation.
"""

import asyncio
from google import genai
from pydantic import BaseModel, Field
from typing import Optional

class TestSchema(BaseModel):
    """Simple test schema"""
    message: str = Field(description="A test message")
    confidence: float = Field(description="Confidence score 0-1")
    reasoning: Optional[str] = Field(description="Why this answer", default=None)

async def test_structured_output():
    """Test structured output with official pattern."""
    
    # Load API key from config
    from adk_config import get_gemini_client
    client = get_gemini_client()
    
    prompt = """
    Analyze this statement: "The sky is blue on a clear day."
    
    Provide your analysis in the specified JSON format.
    """
    
    print("📝 Testing structured output with official documentation pattern...")
    print(f"🔧 SDK Version: google-genai==1.54.0")
    print(f"📋 Using config dict format (not GenerateContentConfig object)")
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt],
            config={
                "response_mime_type": "application/json",
                "response_json_schema": TestSchema.model_json_schema(),
            },
        )
        
        print(f"\n✅ SUCCESS! Raw response:")
        print(response.text)
        
        # Validate with Pydantic
        result = TestSchema.model_validate_json(response.text)
        print(f"\n✅ Pydantic validation passed!")
        print(f"   Message: {result.message}")
        print(f"   Confidence: {result.confidence}")
        print(f"   Reasoning: {result.reasoning}")
        
    except Exception as e:
        print(f"\n❌ FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_structured_output())
