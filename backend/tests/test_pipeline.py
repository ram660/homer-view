"""
Test the complete AI pipeline with Gemini-only approach
Run this to verify everything works end-to-end
"""

import os
import sys
import asyncio

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def main():
    try:
        from agents.detection_agent import DetectionAgent
        from agents.analysis_agent import AnalysisAgent
        from PIL import Image
        import io
        
        print("=" * 70)
        print("🧪 TESTING COMPLETE AI PIPELINE (GEMINI-ONLY)")
        print("=" * 70)
        
        # Create a test image
        print("\n1️⃣ Creating test image...")
        test_image = Image.new('RGB', (800, 600), color='lightgray')
        # Add some visual elements to simulate damage
        from PIL import ImageDraw
        draw = ImageDraw.Draw(test_image)
        draw.rectangle([100, 100, 300, 200], fill='brown', outline='darkbrown')
        draw.text((110, 230), "Simulated water stain", fill='black')
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        test_image.save(img_byte_arr, format='PNG')
        image_bytes = img_byte_arr.getvalue()
        print("   ✅ Test image created")
        
        # Test Detection Agent
        print("\n2️⃣ Testing Detection Agent (Gemini Vision)...")
        detection_agent = DetectionAgent()
        detections, context = await detection_agent.execute(image_bytes)
        print(f"   ✅ Detected {len(detections)} damage instances")
        print(f"   ✅ Room type: {context['room_type']}")
        
        if detections:
            print(f"\n   📋 Detection details:")
            for i, det in enumerate(detections, 1):
                print(f"      {i}. {det.get('damage_type', 'unknown')}")
                print(f"         Confidence: {det.get('confidence', 0):.2%}")
                print(f"         Severity: {det.get('severity_score', 0)}/10")
        
        # Test Analysis Agent
        print("\n3️⃣ Testing Analysis Agent (Gemini 3 Pro)...")
        analysis_agent = AnalysisAgent()
        analysis = await analysis_agent.execute(image_bytes, detections, context)
        print(f"   ✅ Analysis complete")
        print(f"   ✅ Severity: {analysis.get('severity', 'unknown')}")
        print(f"   ✅ Urgency: {analysis.get('urgency_score', 0)}/10")
        print(f"   ✅ Professional required: {analysis.get('professional_required', False)}")
        
        # Show summary
        print("\n" + "=" * 70)
        print("✅ COMPLETE PIPELINE TEST SUCCESSFUL!")
        print("=" * 70)
        print("\n📊 SUMMARY:")
        print(f"   ├─ Detection: {len(detections)} issues found")
        print(f"   ├─ Context: {context['room_type']} / {context['damage_location']}")
        print(f"   ├─ Severity: {analysis.get('severity', 'N/A')}")
        print(f"   ├─ Urgency: {analysis.get('urgency_score', 0)}/10")
        print(f"   └─ Recommendation: {analysis.get('recommended_actions', ['N/A'])[0]}")
        
        print("\n💡 READY TO USE:")
        print("   1. Start API: python api/main.py")
        print("   2. Open: http://localhost:8000/docs")
        print("   3. Upload real damage photo")
        print("   4. Get instant AI analysis!")
        
        print("\n" + "=" * 70 + "\n")
        
        return True
        
    except ImportError as e:
        print("\n❌ ERROR: Missing dependencies")
        print(f"   {str(e)}")
        print("\n💡 Solution:")
        print("   pip install -r requirements.txt")
        return False
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\n🔍 Check:")
        print("   1. .env file has GEMINI_API_KEY")
        print("   2. API key is valid")
        print("   3. Network connection works")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
