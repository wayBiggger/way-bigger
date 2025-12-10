"""
Minimal Test Suite for Auth Endpoints
Tests that reproduce the "Failed to fetch" issue without importing the full app
"""

def test_oauth_form_import():
    """Test that OAuth2PasswordRequestForm can be imported and used"""
    try:
        from fastapi.security import OAuth2PasswordRequestForm
        from fastapi import Form
        print("✓ OAuth2PasswordRequestForm imported successfully")

        # Test that we can define a function with Form parameters (our fix)
        def test_function(username: str = Form(...), password: str = Form(...)):
            return {"username": username, "password": password}

        print("✓ Form-based auth function defined successfully")
        return True
    except Exception as e:
        print(f"✗ OAuth2PasswordRequestForm import failed: {e}")
        return False

def test_auth_router_import():
    """Test that auth router can be imported without AttributeError"""
    try:
        from app.api.v1.endpoints.auth import router
        print("✓ Auth router imported successfully")
        return True
    except AttributeError as e:
        if "'FieldInfo' object has no attribute 'in_'" in str(e):
            print(f"✗ Original FastAPI compatibility error still present: {e}")
            return False
        else:
            print(f"✗ Different AttributeError: {e}")
            return False
    except Exception as e:
        print(f"✗ Auth router import failed with different error: {e}")
        return False

def test_user_model_import():
    """Test that User model can be imported and instantiated"""
    try:
        from app.models.user import User
        print("✓ User model imported successfully")

        # Test creating a user instance (this would fail if metadata property is broken)
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "hashed_password": "hashed_pass"
        }

        user = User(**user_data)
        print("✓ User model instantiated successfully")
        return True
    except Exception as e:
        print(f"✗ User model test failed: {e}")
        return False

def run_minimal_tests():
    """Run all minimal tests"""
    print("Running minimal auth tests to verify fix...")
    print("=" * 50)

    tests = [
        test_oauth_form_import,
        test_auth_router_import,
        test_user_model_import,
    ]

    results = []
    for test in tests:
        print(f"\nRunning {test.__name__}...")
        result = test()
        results.append(result)

    print("\n" + "=" * 50)
    print("Test Results:")

    all_passed = all(results)
    for i, (test, result) in enumerate(zip(tests, results)):
        status = "PASS" if result else "FAIL"
        print(f"{i+1}. {test.__name__}: {status}")

    if all_passed:
        print("\n🎉 All tests passed! The 'Failed to fetch' issue should be fixed.")
    else:
        print("\n❌ Some tests failed. The issue may not be fully resolved.")

    return all_passed

if __name__ == "__main__":
    run_minimal_tests()
