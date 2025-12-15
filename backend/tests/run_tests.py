"""
Simple Test Runner - No external dependencies
Run basic API tests using only standard library
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def print_test(name):
    print(f"\n{'='*60}")
    print(f"🧪 {name}")
    print('='*60)

def test_project_api():
    print_test("Project API Tests")
    
    # Test 1: Create Project
    print("\n1. Creating project...")
    response = requests.post(
        f"{BASE_URL}/projects",
        json={
            "user_id": "test_user",
            "project_type": "kitchen",
            "user_prompt": "Modern kitchen",
            "budget_cap_cad": 20000
        }
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        project_data = response.json()
        print(f"   ✅ Created project: {project_data.get('project_id')}")
        project_id = project_data['project_id']
        
        # Test 2: Get Budget
        print("\n2. Getting budget...")
        budget_response = requests.get(f"{BASE_URL}/projects/{project_id}/budget")
        print(f"   Status: {budget_response.status_code}")
        if budget_response.status_code == 200:
            budget = budget_response.json()
            print(f"   ✅ Budget: ${budget.get('budget_cap_cad')}")
            print(f"   ✅ Remaining: ${budget.get('remaining_budget_cad')}")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # Test 3: List Projects
    print("\n3. Listing projects...")
    list_response = requests.get(f"{BASE_URL}/projects/user/test_user")
    print(f"   Status: {list_response.status_code}")
    if list_response.status_code == 200:
        data = list_response.json()
        print(f"   ✅ Found {len(data.get('projects', []))} projects")
    else:
        print(f"   ❌ Failed: {list_response.text}")


def test_contractor_api():
    print_test("Contractor API Tests")
    
    # Test 1: Search Contractors
    print("\n1. Searching contractors...")
    response = requests.get(
        f"{BASE_URL}/contractors/search",
        params={"location": "Vancouver", "specialty": "plumbing"}
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        contractors = data.get('contractors', [])
        print(f"   ✅ Found {len(contractors)} contractors")
        if contractors:
            print(f"   ✅ First: {contractors[0].get('name')}")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # Test 2: Validate Quote
    print("\n2. Validating quote...")
    response = requests.post(
        f"{BASE_URL}/contractors/validate-quote",
        data={
            "quote_amount": "15000",
            "project_type": "kitchen",
            "scope": "Full renovation"
        }
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Assessment: {data.get('assessment')}")
    else:
        print(f"   ❌ Failed: {response.text}")


def test_community_api():
    print_test("Community API Tests")
    
    print("\n1. Getting community feed...")
    response = requests.get(f"{BASE_URL}/community/feed?filter_by=latest")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        posts = data.get('posts', [])
        print(f"   ✅ Found {len(posts)} posts")
        if posts:
            print(f"   ✅ First post: {posts[0].get('title')}")
    else:
        print(f"   ❌ Failed: {response.text}")


def test_design_api():
    print_test("Design Discovery API Tests")
    
    # Test 1: Search Designs
    print("\n1. Searching designs...")
    response = requests.get(
        f"{BASE_URL}/designs/search",
        params={"style": "modern", "room_type": "kitchen"}
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        designs = data.get('designs', [])
        print(f"   ✅ Found {len(designs)} designs")
    else:
        print(f"   ❌ Failed: {response.text}")
    
    # Test 2: Get Categories
    print("\n2. Getting categories...")
    response = requests.get(f"{BASE_URL}/designs/categories")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        categories = data.get('categories', [])
        print(f"   ✅ Found {len(categories)} categories")
    else:
        print(f"   ❌ Failed: {response.text}")


def run_all_tests():
    print("\n" + "="*60)
    print("🚀 BACKEND API TEST SUITE")
    print("="*60)
    print("\nPrerequisites: Backend running on http://localhost:8000")
    
    try:
        # Check if backend is running
        response = requests.get(f"{BASE_URL}/../docs")
        if response.status_code != 200:
            print("\n❌ Backend not reachable!")
            return
    except Exception as e:
        print(f"\n❌ Cannot connect to backend: {e}")
        print("   Make sure backend is running!")
        return
    
    test_project_api()
    test_contractor_api()
    test_community_api()
    test_design_api()
    
    print("\n" + "="*60)
    print("✅ API TESTS COMPLETE")
    print("="*60)
    print("\n")


if __name__ == "__main__":
    run_all_tests()
