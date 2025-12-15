"""
Test the Design Studio endpoint with a simple text-to-image request
"""
import requests

url = "http://localhost:8000/api/v1/design/studio"

# Simple text-to-image test
data = {
    "prompt": "Modern kitchen with white cabinets and marble countertops",
    "creativity": "0.7"
}

print(f"Sending request to {url}")
print(f"Data: {data}")

response = requests.post(url, data=data)

print(f"\nResponse status: {response.status_code}")
print(f"Response headers: {dict(response.headers)}")

if response.ok:
    print(f"\n✅ Success!")
    result = response.json()
    print(f"Image URL length: {len(result.get('image_url', ''))}")
    print(f"Seed: {result.get('seed')}")
    print(f"Metadata: {result.get('metadata')}")
else:
    print(f"\n❌ Error: {response.text}")
