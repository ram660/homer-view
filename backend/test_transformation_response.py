"""
Test what data is returned from transformation endpoint
"""
import requests
import json
import base64
from io import BytesIO
from PIL import Image

# Create a simple test image
img = Image.new('RGB', (512, 512), color='white')
buffer = BytesIO()
img.save(buffer, format='JPEG')
buffer.seek(0)

url = "http://localhost:8000/api/v1/design/studio"

files = {
    "original_image": ("test.jpg", buffer, "image/jpeg")
}

data = {
    "prompt": "Modern white kitchen with marble countertops",
    "creativity": "0.7"
}

print(f"Sending request to {url}")
response = requests.post(url, files=files, data=data)

print(f"\nResponse status: {response.status_code}")

if response.ok:
    print("✅ Success!")
    result = response.json()
    
    print("\n📊 Response Keys:")
    for key in result.keys():
        print(f"  • {key}")
    
    # Check metadata structure
    if 'metadata' in result:
        metadata = result['metadata']
        print("\n🔍 Metadata Keys:")
        for key in metadata.keys():
            value = metadata[key]
            if isinstance(value, list):
                print(f"  • {key}: [{len(value)} items]")
            elif isinstance(value, dict):
                print(f"  • {key}: {{{', '.join(value.keys())}}}")
            else:
                print(f"  • {key}: {value}")
        
        # Check for tutorial_videos
        if 'tutorial_videos' in metadata:
            print(f"\n📹 Tutorial Videos ({len(metadata['tutorial_videos'])} items):")
            for video in metadata['tutorial_videos'][:2]:
                print(f"  • {video.get('title', 'N/A')}")
                print(f"    Channel: {video.get('channel', 'N/A')}")
                print(f"    URL: {video.get('url', 'N/A')}")
        else:
            print("\n❌ No tutorial_videos in metadata")
        
        # Check for product_links
        if 'product_links' in metadata:
            print(f"\n🛒 Product Links ({len(metadata['product_links'])} groups):")
            for material_name, links in list(metadata['product_links'].items())[:2]:
                print(f"  • {material_name}: {len(links)} links")
                if links:
                    print(f"    First link: {links[0].get('retailer', 'N/A')} - {links[0].get('url', 'N/A')[:50]}...")
        else:
            print("\n❌ No product_links in metadata")
    
    # Save full response for inspection
    with open('test_transformation_response.json', 'w') as f:
        # Don't save the base64 image, too large
        result_copy = result.copy()
        if 'image_url' in result_copy and result_copy['image_url'].startswith('data:'):
            result_copy['image_url'] = f"<base64 image, {len(result_copy['image_url'])} chars>"
        json.dump(result_copy, f, indent=2)
    
    print("\n💾 Full response saved to test_transformation_response.json")
else:
    print(f"❌ Error: {response.text}")
