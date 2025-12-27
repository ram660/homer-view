import asyncio
import logging
import sys
import os

# Add backend to path
sys.path.append(r"c:\Users\ramma\Downloads\home-owner\backend")

from services.product_comparison_service import product_comparison_service

# Setup logging
logging.basicConfig(level=logging.INFO)

async def verify():
    print("🚀 Starting Deep Research Verification...")
    
    # Load test image
    img_path = r"C:\Users\ramma\.gemini\antigravity\brain\e9d0ff70-deca-4fb0-b34e-55c6995c6e75\uploaded_image_1766355598117.jpg"
    try:
        with open(img_path, "rb") as f:
            img_bytes = f.read()
        print(f"✅ Loaded test image ({len(img_bytes)} bytes)")
    except Exception as e:
        print(f"⚠️ Could not load image: {e}")
        img_bytes = None

    products = [
        {"name": "Peel and Stick Vinyl Tile", "url": "https://example.com/peel-stick"},
        {"name": "Ceramic Subway Tile", "url": "https://example.com/ceramic"}
    ]

    print("📊 Calling compare_products with Deep Research enabled...")
    try:
        result = await product_comparison_service.compare_products(
            products=products,
            image_bytes_list=[img_bytes] if img_bytes else None,
            comparison_criteria="feasibility for DIY beginner",
            include_visuals=False # Skip actual image gen to save time/tokens for now
        )

        print("\n🔎 VERIFICATION RESULTS:")
        
        # Check Battle Card
        if "battle_card" in result:
            print("✅ Battle Card Generated")
            print(result["battle_card"].get("headers", []))
        else:
            print("❌ Battle Card MISSING")

        # Check Feasibility
        details = result.get("product_details", [])
        for p in details:
            name = p.get("basic_info", {}).get("name")
            feasibility = p.get("feasibility")
            if feasibility:
                score = feasibility.get("feasibility_score")
                print(f"✅ Feasibility for {name}: {score}/100")
                print(f"   Breakdown: {feasibility.get('feasibility_breakdown')}")
            else:
                print(f"❌ Feasibility MISSING for {name}")

    except Exception as e:
        print(f"❌ Error during verification: {e}")

if __name__ == "__main__":
    asyncio.run(verify())
