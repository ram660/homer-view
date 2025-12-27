"""
Test Script for Comprehensive Analysis Endpoint

Tests the new /api/v1/design/analyze/comprehensive endpoint
that returns 500+ fields of room analysis.

Usage:
    python test_comprehensive_endpoint.py

Prerequisites:
    - Backend server running (uvicorn api.main:app --reload --port 8000)
    - At least one test image in uploads/ directory
"""

import asyncio
import httpx
from pathlib import Path
import json


async def test_comprehensive_analysis():
    """Test the comprehensive analysis endpoint with sample images"""
    
    # Find test images
    uploads_dir = Path(__file__).parent / "uploads"
    test_images = list(uploads_dir.glob("*.jpg")) + list(uploads_dir.glob("*.png"))
    
    if not test_images:
        print("❌ No test images found in uploads/ directory")
        print("Please add at least one test image (kitchen.jpg, bathroom.png, etc.)")
        return
    
    # Use up to 3 images
    images_to_test = test_images[:3]
    print(f"\n📸 Testing with {len(images_to_test)} images:")
    for img in images_to_test:
        print(f"   - {img.name}")
    
    # Prepare request
    url = "http://localhost:8000/api/v1/design/analyze/comprehensive"
    
    files = [("images", (img.name, open(img, "rb"), "image/jpeg")) for img in images_to_test]
    data = {
        "room_type": "kitchen",
        "project_type": "renovation",
        "user_prompt": "I want to modernize my kitchen with new appliances and updated finishes"
    }
    
    print(f"\n🚀 Sending request to {url}...")
    print(f"   Room type: {data['room_type']}")
    print(f"   Project type: {data['project_type']}")
    
    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(url, files=files, data=data)
            
            # Close file handles
            for _, (_, file_obj, _) in files:
                file_obj.close()
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"\n✅ SUCCESS! Received comprehensive analysis")
                print(f"\n📊 Summary:")
                print(f"   Session ID: {result.get('session_id')}")
                print(f"   Images analyzed: {result.get('image_count')}")
                print(f"   Analysis timestamp: {result.get('analysis_timestamp')}")
                
                # Dimension analysis
                dim = result.get('dimension_analysis', {})
                if dim:
                    print(f"\n📐 Dimension Analysis:")
                    print(f"   Total fields: {len(str(dim))} chars")
                    if isinstance(dim, dict):
                        print(f"   Keys: {', '.join(list(dim.keys())[:5])}...")
                
                # Hazard analysis
                hazard = result.get('hazard_analysis', {})
                if hazard:
                    print(f"\n🚨 Hazard Analysis:")
                    print(f"   Total hazards: {hazard.get('total_hazards', 0)}")
                    print(f"   High severity: {hazard.get('high_severity_count', 0)}")
                
                # Condition analysis
                condition = result.get('condition_analysis', {})
                if condition:
                    print(f"\n🔍 Condition Analysis:")
                    print(f"   Assessment: {condition.get('assessment_text', '')[:100]}...")
                
                # Image analysis
                img_analysis = result.get('image_analysis', {})
                if img_analysis:
                    print(f"\n🎨 Image Analysis (Enhanced 500+ fields):")
                    print(f"   Total fields: {len(str(img_analysis))} chars")
                    if isinstance(img_analysis, dict):
                        print(f"   Top-level keys: {', '.join(img_analysis.keys())}")
                
                # Summary
                summary = result.get('summary', {})
                if summary:
                    print(f"\n📝 Quick Summary:")
                    print(f"   Objects detected: {summary.get('objects_detected', 0)}")
                    print(f"   Materials cataloged: {summary.get('materials_cataloged', 0)}")
                    print(f"   Colors in palette: {summary.get('colors_in_palette', 0)}")
                    print(f"   Renovation opportunities: {summary.get('renovation_opportunities', 0)}")
                    print(f"   Lighting fixtures: {summary.get('lighting_fixtures', 0)}")
                
                # Total size
                total_size = result.get('total_analysis_size_chars', 0)
                print(f"\n💾 Total Analysis Size: {total_size:,} characters")
                
                # Save to file
                output_file = Path(__file__).parent / "test_comprehensive_result.json"
                with open(output_file, "w") as f:
                    json.dump(result, f, indent=2)
                print(f"\n💾 Full result saved to: {output_file}")
                
            else:
                print(f"\n❌ ERROR: {response.status_code}")
                print(f"   {response.text}")
                
    except httpx.ConnectError:
        print(f"\n❌ Connection error: Is the backend server running?")
        print(f"   Run: python -m uvicorn api.main:app --reload --port 8000")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("=" * 60)
    print("Comprehensive Analysis Endpoint Test")
    print("=" * 60)
    asyncio.run(test_comprehensive_analysis())
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)
