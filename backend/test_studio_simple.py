import requests
import json
from io import BytesIO
from PIL import Image

# Create test image
img = Image.new('RGB', (512, 512), color='white')
buffer = BytesIO()
img.save(buffer, format='JPEG')
buffer.seek(0)

url = 'http://localhost:8000/api/v1/design/studio'

files = {'original_image': ('test.jpg', buffer, 'image/jpeg')}
data = {'prompt': 'Modern white kitchen with marble countertops', 'creativity': '0.7'}

print('Sending request to', url)
response = requests.post(url, files=files, data=data, timeout=120)

print('Response status:', response.status_code)

if response.ok:
    result = response.json()
    print('SUCCESS!')
    print('Response keys:', list(result.keys()))
    
    if 'metadata' in result:
        metadata = result['metadata']
        print('\nMetadata keys:', list(metadata.keys()))
        
        has_tutorials = 'tutorial_videos' in metadata
        has_products = 'product_links' in metadata
        has_costs = 'cost_estimate' in metadata
        
        print(f'\nHas tutorial_videos: {has_tutorials}')
        print(f'Has product_links: {has_products}')
        print(f'Has cost_estimate: {has_costs}')
        
        if has_tutorials:
            print(f'  - {len(metadata["tutorial_videos"])} tutorial videos')
        if has_products:
            print(f'  - {len(metadata["product_links"])} product groups')
        if has_costs:
            cost = metadata["cost_estimate"]
            print(f'  - Total cost: ${cost.get("total_material_cost", 0) + cost.get("total_labor_cost", 0)}')
else:
    print('ERROR:', response.text[:500])
