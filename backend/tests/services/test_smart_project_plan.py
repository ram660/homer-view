"""
Test script for /unified/smart-project-plan endpoint.

Tests all 6 intelligence services integration:
1. VideoAnalysisService
2. MaterialIntelligenceEngine
3. SpatialStepOptimizer
4. RiskAwareTutorialSelector
5. IntelligentCostPredictor
6. EnhancedImageAnalyzer

Usage:
    python test_smart_project_plan.py
"""

import requests
import json
import base64
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
ENDPOINT = f"{API_BASE_URL}/api/v1/unified/smart-project-plan"

# Test image (use existing image from uploads folder)
TEST_IMAGE_PATH = Path(__file__).parent.parent.parent / "uploads" / "c3b8fed8-85f7-48ce-96f6-829d085540be.jpg"

def load_test_image():
    """Load and encode test image"""
    if not TEST_IMAGE_PATH.exists():
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        print(f"Looking in: {TEST_IMAGE_PATH.absolute()}")
        return None
    
    with open(TEST_IMAGE_PATH, "rb") as f:
        image_bytes = f.read()
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:image/jpeg;base64,{image_base64}"

def test_smart_project_plan():
    """Test the unified smart project plan endpoint"""
    
    print("🧪 Testing /unified/smart-project-plan endpoint...")
    print("=" * 60)
    
    # Load test image
    image_data = load_test_image()
    if not image_data:
        return False
    
    # Prepare request payload
    payload = {
        "images": [image_data],
        "user_goals": "Install new subway tile backsplash behind the stove area. Remove old tiles first. Modern white grout.",
        "project_type": "kitchen",
        "video_urls": [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Sample YouTube URL
        ],
        "user_preferences": {
            "skill_level": "INTERMEDIATE",
            "budget_cad": 2000.0,
            "timeline_preference": "normal",
            "owned_tools": ["drill", "level", "trowel", "tile cutter"]
        }
    }
    
    print("\n📤 Sending request...")
    print(f"Images: {len(payload['images'])}")
    print(f"User Goals: {payload['user_goals']}")
    print(f"Project Type: {payload['project_type']}")
    print(f"Skill Level: {payload['user_preferences']['skill_level']}")
    print(f"Budget: ${payload['user_preferences']['budget_cad']}")
    
    try:
        response = requests.post(
            ENDPOINT,
            json=payload,
            timeout=120  # 2 minutes timeout for complex processing
        )
        
        print(f"\n📥 Response Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ Error: {response.text}")
            return False
        
        # Parse response
        result = response.json()
        
        print("\n✅ Response received successfully!")
        print("=" * 60)
        
        # Validate response structure
        print("\n🔍 Validating response structure...")
        
        checks = {
            "plan_id": "plan_id" in result,
            "generated_at": "generated_at" in result,
            "analyzed_videos": "analyzed_videos" in result and len(result.get("analyzed_videos", [])) > 0,
            "selected_tutorial": "selected_tutorial" in result,
            "tutorial_compatibility_score": "tutorial_compatibility_score" in result,
            "material_plan": "material_plan" in result,
            "optimized_timeline": "optimized_timeline" in result,
            "risk_assessment": "risk_assessment" in result,
            "cost_prediction": "cost_prediction" in result,
            "project_summary": "project_summary" in result,
        }
        
        all_passed = True
        for check_name, passed in checks.items():
            status = "✅" if passed else "❌"
            print(f"{status} {check_name}: {passed}")
            if not passed:
                all_passed = False
        
        if not all_passed:
            print("\n❌ Some required fields are missing!")
            return False
        
        # Print summary of each service
        print("\n📊 Service Results Summary")
        print("=" * 60)
        
        # 1. Video Analysis
        print("\n1️⃣ VideoAnalysisService:")
        videos = result.get("analyzed_videos", [])
        print(f"   Analyzed {len(videos)} video(s)")
        if videos:
            print(f"   Selected: {result['selected_tutorial']['title']}")
            print(f"   Compatibility: {result['tutorial_compatibility_score']}%")
        
        # 2. Material Intelligence
        print("\n2️⃣ MaterialIntelligenceEngine:")
        mat_plan = result.get("material_plan", {})
        print(f"   REUSE: {len(mat_plan.get('reuse_items', []))} items")
        print(f"   REMOVE: {len(mat_plan.get('remove_items', []))} items")
        print(f"   BUY: {len(mat_plan.get('buy_items', []))} items")
        print(f"   Sustainability Score: {mat_plan.get('sustainability_score', 0)}/100")
        print(f"   Total Savings: ${mat_plan.get('total_reuse_savings', 0):.2f}")
        
        # 3. Spatial Step Optimizer
        print("\n3️⃣ SpatialStepOptimizer:")
        timeline = result.get("optimized_timeline", {})
        steps = timeline.get("steps", [])
        print(f"   Total Steps: {len(steps)}")
        print(f"   Duration: {timeline.get('total_duration_minutes', 0)} minutes")
        print(f"   Critical Path: {len(timeline.get('critical_path', []))} steps")
        
        # 4. Risk Aware Tutorial Selector
        print("\n4️⃣ RiskAwareTutorialSelector:")
        risk = result.get("risk_assessment", {})
        print(f"   Overall Risk: {risk.get('overall_risk_level', 'UNKNOWN')}")
        print(f"   Suitable for User: {risk.get('suitable_for_user', False)}")
        print(f"   Safety Warnings: {len(risk.get('safety_warnings', []))}")
        print(f"   Required Skills: {len(risk.get('required_skills', []))}")
        print(f"   Required Tools: {len(risk.get('required_tools', []))}")
        
        # 5. Intelligent Cost Predictor
        print("\n5️⃣ IntelligentCostPredictor:")
        cost = result.get("cost_prediction", {})
        print(f"   Base Cost: ${cost.get('base_cost_cad', 0):.2f}")
        print(f"   Final Estimate: ${cost.get('final_estimate_cad', 0):.2f}")
        print(f"   Confidence: {cost.get('confidence', 'UNKNOWN')}")
        print(f"   Budget Status: {cost.get('budget_status', 'UNKNOWN')}")
        confidence_interval = cost.get('confidence_interval', {})
        print(f"   Range: ${confidence_interval.get('low', 0):.2f} - ${confidence_interval.get('high', 0):.2f}")
        
        # 6. Project Summary
        print("\n6️⃣ ProjectSummary:")
        summary = result.get("project_summary", {})
        print(f"   Title: {summary.get('title', 'N/A')}")
        print(f"   Difficulty: {summary.get('difficulty', 'N/A')}")
        print(f"   Duration: {summary.get('estimated_duration', 'N/A')}")
        print(f"   Cost Range: {summary.get('estimated_cost_range', 'N/A')}")
        
        # Processing metrics
        print("\n⏱️ Performance:")
        print(f"   Processing Time: {result.get('processing_time_ms', 0)} ms")
        print(f"   Confidence: {result.get('confidence', 'UNKNOWN')}")
        
        # Save full response for inspection
        output_file = Path(__file__).parent / "test_smart_plan_response.json"
        with open(output_file, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\n💾 Full response saved to: {output_file}")
        
        print("\n" + "=" * 60)
        print("✅ All tests passed! Smart Project Plan endpoint working correctly.")
        return True
        
    except requests.exceptions.Timeout:
        print("\n❌ Request timed out after 120 seconds")
        print("The endpoint might be processing but taking too long.")
        return False
    
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Could not connect to {API_BASE_URL}")
        print("Make sure the backend server is running: python -m uvicorn api.main:app --reload")
        return False
    
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_smart_project_plan()
    exit(0 if success else 1)
