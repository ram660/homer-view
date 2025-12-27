"""Debug script to see raw Gemini response with structured JSON output"""

import asyncio
import json
from pathlib import Path
import google.generativeai as genai
from config import settings

genai.configure(api_key=settings.gemini_api_key)


async def test_structured_output():
    """Test what Gemini actually returns with response_mime_type='application/json'"""
    
    model = genai.GenerativeModel("gemini-2.0-flash-exp")
    
    prompt = """Analyze this simple project and return JSON:

{
  "project_type": "Kitchen Renovation",
  "cost_estimate": {
    "low": 5000,
    "high": 15000
  },
  "materials": ["cabinets", "countertop", "flooring"]
}"""
    
    print("=" * 80)
    print("TESTING GEMINI STRUCTURED JSON OUTPUT")
    print("=" * 80)
    print("\n🔄 Calling Gemini with response_mime_type='application/json'...\n")
    
    response = await model.generate_content_async(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.2,
            max_output_tokens=1000,
            response_mime_type="application/json",
        ),
    )
    
    print("📦 RAW RESPONSE OBJECT:")
    print(f"   Type: {type(response)}")
    print(f"   Has 'text' attribute: {hasattr(response, 'text')}")
    print(f"   Has 'candidates' attribute: {hasattr(response, 'candidates')}")
    
    if hasattr(response, 'text'):
        text = response.text
        print(f"\n📝 RESPONSE.TEXT:")
        print(f"   Length: {len(text)} characters")
        print(f"   Type: {type(text)}")
        print(f"   First 200 chars: {text[:200]}")
        print(f"   Last 100 chars: ...{text[-100:]}")
        
        print(f"\n🔍 JSON PARSING TEST:")
        try:
            parsed = json.loads(text)
            print(f"   ✅ SUCCESS: Direct json.loads() worked!")
            print(f"   Parsed type: {type(parsed)}")
            print(f"   Keys: {list(parsed.keys()) if isinstance(parsed, dict) else 'N/A'}")
            print(f"\n📊 PARSED DATA:")
            print(json.dumps(parsed, indent=2))
        except json.JSONDecodeError as e:
            print(f"   ❌ FAILED: {e}")
            print(f"   Error at position: {e.pos}")
            print(f"   Context: ...{text[max(0, e.pos-50):e.pos+50]}...")
    
    if hasattr(response, 'candidates'):
        print(f"\n📋 CANDIDATES:")
        for idx, candidate in enumerate(response.candidates):
            print(f"   Candidate {idx}:")
            if hasattr(candidate, 'content'):
                print(f"      Has content: {hasattr(candidate.content, 'parts')}")
                if hasattr(candidate.content, 'parts'):
                    print(f"      Parts count: {len(candidate.content.parts)}")
                    for part_idx, part in enumerate(candidate.content.parts):
                        print(f"      Part {part_idx} type: {type(part)}")
                        if hasattr(part, 'text'):
                            print(f"      Part {part_idx} text length: {len(part.text)}")


if __name__ == "__main__":
    asyncio.run(test_structured_output())
