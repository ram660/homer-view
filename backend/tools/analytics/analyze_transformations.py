import sqlite3
import json
from datetime import datetime

conn = sqlite3.connect('homerview_ai.db')
cursor = conn.cursor()

# Get recent transformations
cursor.execute('SELECT COUNT(*) FROM transformations')
count = cursor.fetchone()[0]
print(f'Total transformations: {count}\n')

if count > 0:
    cursor.execute('''
        SELECT id, style, prompt, dimension_analysis, material_calculation, created_at
        FROM transformations
        ORDER BY created_at DESC
        LIMIT 3
    ''')
    
    for i, row in enumerate(cursor.fetchall(), 1):
        tid, style, prompt, dim_json, mat_json, created = row
        print('=' * 80)
        print(f'Transformation #{i}')
        print('=' * 80)
        print(f'ID: {tid}')
        print(f'Style: {style}')
        print(f'Prompt: {prompt[:100] if prompt else "None"}...')
        print(f'Created: {created}')
        
        print('\n📊 Data Check:')
        if dim_json:
            dim = json.loads(dim_json)
            print(f'  ✓ Dimension Analysis: {list(dim.keys())}')
        else:
            print('  ✗ No dimension analysis')
            
        if mat_json:
            mat = json.loads(mat_json)
            print(f'  ✓ Material Calculation keys: {list(mat.keys())}')
            
            # Check for tutorial_videos and product_links
            if 'tutorial_videos' in mat:
                print(f'    → tutorial_videos: {len(mat["tutorial_videos"])} items')
                if mat["tutorial_videos"]:
                    print(f'      First video: {mat["tutorial_videos"][0].get("title", "N/A")}')
            else:
                print('    ✗ Missing tutorial_videos')
                
            if 'product_links' in mat:
                print(f'    → product_links: {len(mat["product_links"])} groups')
                for material_name in list(mat["product_links"].keys())[:2]:
                    links = mat["product_links"][material_name]
                    print(f'      {material_name}: {len(links)} links')
            else:
                print('    ✗ Missing product_links')
        else:
            print('  ✗ No material calculation')
        print()

conn.close()
