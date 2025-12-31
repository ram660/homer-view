"""
Test bcrypt password truncation fix
"""
import sys
sys.path.insert(0, 'backend')

from auth.simple_auth import hash_password, verify_password

# Test cases
test_passwords = [
    "short123",  # Short password
    "a" * 72,  # Exactly 72 characters (ASCII)
    "a" * 100,  # Over 72 characters (ASCII)
    "Test123!@#$%^&*()" * 10,  # 180 characters
]

print("Testing password hashing with bcrypt 72-byte limit fix...\n")

for i, password in enumerate(test_passwords, 1):
    try:
        byte_length = len(password.encode('utf-8'))
        char_length = len(password)
        
        print(f"Test {i}:")
        print(f"  Password length: {char_length} chars, {byte_length} bytes")
        print(f"  Sample: {password[:20]}..." if len(password) > 20 else f"  Password: {password}")
        
        # Hash the password
        hashed = hash_password(password)
        print(f"  [OK] Hashed successfully")
        
        # Verify it
        verified = verify_password(password, hashed)
        if verified:
            print(f"  [OK] Verification passed")
        else:
            print(f"  [FAIL] Verification FAILED!")
            
    except Exception as e:
        print(f"  [ERROR] {e}")
    
    print()

print("All tests completed!")
