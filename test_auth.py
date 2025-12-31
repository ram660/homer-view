"""
Quick test script to verify authentication endpoints
Run this after starting the backend server
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_signup():
    """Test user signup"""
    print("\n🧪 Testing Signup...")
    
    data = {
        "email": "test@example.com",
        "password": "test123",
        "full_name": "Test User",
        "phone_number": "555-1234"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/signup", json=data)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Signup successful!")
            return response.json()
        else:
            print("❌ Signup failed")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_login():
    """Test user login"""
    print("\n🧪 Testing Login...")
    
    data = {
        "email": "test@example.com",
        "password": "test123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json=data)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Login successful!")
            return response.json()
        else:
            print("❌ Login failed")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_get_user(token):
    """Test getting current user info"""
    print("\n🧪 Testing Get User Info...")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Get user info successful!")
            return response.json()
        else:
            print("❌ Get user info failed")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def main():
    print("=" * 60)
    print("🔐 Authentication Endpoint Tests")
    print("=" * 60)
    
    # Test signup
    signup_result = test_signup()
    
    # Test login
    login_result = test_login()
    
    # Test get user info
    if login_result and "access_token" in login_result:
        test_get_user(login_result["access_token"])
    
    print("\n" + "=" * 60)
    print("✅ All tests complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()

