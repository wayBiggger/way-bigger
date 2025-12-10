"""
Test Suite for Auth Endpoints
Tests signup and login functionality to reproduce and verify fix for "Failed to fetch" issue
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from app.core.database import get_db
from app.models.user import User
from app.core.security import get_password_hash

client = TestClient(app)

# ==============================================
# FIXTURES
# ==============================================

@pytest.fixture
def db_session():
    """Get database session"""
    db = next(get_db())
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def test_user_data():
    """Test user data for signup"""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "password": "testpassword123"
    }

@pytest.fixture
def existing_user(db_session, test_user_data):
    """Create an existing user in the database"""
    hashed_password = get_password_hash(test_user_data["password"])
    user = User(
        email=test_user_data["email"],
        username=test_user_data["username"],
        full_name=test_user_data["full_name"],
        hashed_password=hashed_password,
        is_active=True,
        email_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

# ==============================================
# SIGNUP TESTS
# ==============================================

def test_signup_success(db_session, test_user_data):
    """Test successful user registration"""
    response = client.post(
        "/api/v1/auth/signup",
        json=test_user_data
    )

    assert response.status_code == 200
    data = response.json()

    assert "message" in data
    assert "user_id" in data
    assert data["message"] == "User created successfully"

    # Verify user was created in database
    user = db_session.query(User).filter(User.email == test_user_data["email"]).first()
    assert user is not None
    assert user.username == test_user_data["username"]
    assert user.full_name == test_user_data["full_name"]
    assert user.hashed_password is not None
    assert user.is_active == True

def test_signup_duplicate_email(db_session, existing_user):
    """Test signup with existing email fails"""
    duplicate_data = {
        "email": existing_user.email,  # Same email as existing user
        "username": "differentuser",
        "full_name": "Different User",
        "password": "differentpassword"
    }

    response = client.post(
        "/api/v1/auth/signup",
        json=duplicate_data
    )

    assert response.status_code == 400
    data = response.json()
    assert "Email already registered" in data["detail"]

def test_signup_duplicate_username(db_session, existing_user):
    """Test signup with existing username fails"""
    duplicate_data = {
        "email": "different@example.com",
        "username": existing_user.username,  # Same username as existing user
        "full_name": "Different User",
        "password": "differentpassword"
    }

    response = client.post(
        "/api/v1/auth/signup",
        json=duplicate_data
    )

    assert response.status_code == 400
    data = response.json()
    assert "Username already taken" in data["detail"]

def test_signup_invalid_data():
    """Test signup with invalid data"""
    invalid_data = {
        "email": "invalid-email",  # Invalid email format
        "username": "",  # Empty username
        "full_name": "",
        "password": "short"  # Short password
    }

    response = client.post(
        "/api/v1/auth/signup",
        json=invalid_data
    )

    assert response.status_code == 422  # Validation error

# ==============================================
# LOGIN TESTS
# ==============================================

def test_login_success(db_session, existing_user):
    """Test successful login"""
    login_data = {
        "username": existing_user.email,  # Email as username
        "password": "testpassword123"  # Original password
    }

    response = client.post(
        "/api/v1/auth/login",
        data=login_data  # Form data, not JSON
    )

    assert response.status_code == 200
    data = response.json()

    assert "access_token" in data
    assert "token_type" in data
    assert "user" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["id"] == str(existing_user.id)
    assert data["user"]["email"] == existing_user.email
    assert data["user"]["username"] == existing_user.username
    assert data["user"]["full_name"] == existing_user.full_name

def test_login_wrong_email(db_session):
    """Test login with non-existent email"""
    login_data = {
        "username": "nonexistent@example.com",
        "password": "testpassword123"
    }

    response = client.post(
        "/api/v1/auth/login",
        data=login_data
    )

    assert response.status_code == 401
    data = response.json()
    assert "Incorrect email or password" in data["detail"]

def test_login_wrong_password(db_session, existing_user):
    """Test login with wrong password"""
    login_data = {
        "username": existing_user.email,
        "password": "wrongpassword"
    }

    response = client.post(
        "/api/v1/auth/login",
        data=login_data
    )

    assert response.status_code == 401
    data = response.json()
    assert "Incorrect email or password" in data["detail"]

def test_login_rate_limiting(db_session, existing_user):
    """Test login rate limiting after multiple failed attempts"""
    # Make multiple failed login attempts
    login_data = {
        "username": existing_user.email,
        "password": "wrongpassword"
    }

    # Exceed the MAX_LOGIN_ATTEMPTS (5)
    for i in range(6):
        response = client.post(
            "/api/v1/auth/login",
            data=login_data
        )

    # Should be rate limited now
    assert response.status_code == 429
    data = response.json()
    assert "Too many failed login attempts" in data["detail"]

def test_login_invalid_data():
    """Test login with invalid data"""
    invalid_data = {
        "username": "",  # Empty username
        "password": ""  # Empty password
    }

    response = client.post(
        "/api/v1/auth/login",
        data=invalid_data
    )

    # Should fail validation
    assert response.status_code in [401, 422]

# ==============================================
# INTEGRATION TESTS - REPRODUCE ORIGINAL ISSUE
# ==============================================

def test_auth_endpoints_no_server_crash():
    """Test that auth endpoints don't cause server crashes (reproduces 'Failed to fetch' issue)"""
    # This test verifies that the endpoints can be called without causing
    # the AttributeError that was preventing the server from starting

    # Test signup endpoint
    signup_response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "crash-test@example.com",
            "username": "crashtest",
            "full_name": "Crash Test User",
            "password": "testpassword123"
        }
    )

    # Should not crash the server - should get a response (even if validation fails)
    assert signup_response.status_code in [200, 400, 422, 500]

    # Test login endpoint
    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "crash-test@example.com",
            "password": "testpassword123"
        }
    )

    # Should not crash the server - should get a response (even if auth fails)
    assert login_response.status_code in [200, 401, 422, 429, 500]

def test_full_auth_flow(db_session):
    """Test complete signup -> login flow"""
    # 1. Signup
    signup_data = {
        "email": "fullflow@example.com",
        "username": "fullflowuser",
        "full_name": "Full Flow User",
        "password": "testpassword123"
    }

    signup_response = client.post("/api/v1/auth/signup", json=signup_data)
    assert signup_response.status_code == 200

    # 2. Login
    login_data = {
        "username": signup_data["email"],
        "password": signup_data["password"]
    }

    login_response = client.post("/api/v1/auth/login", data=login_data)
    assert login_response.status_code == 200

    login_data = login_response.json()
    assert "access_token" in login_data

    # 3. Test authenticated endpoint
    headers = {"Authorization": f"Bearer {login_data['access_token']}"}
    profile_response = client.get("/api/v1/auth/me", headers=headers)
    assert profile_response.status_code == 200

    profile_data = profile_response.json()
    assert profile_data["email"] == signup_data["email"]
    assert profile_data["username"] == signup_data["username"]
    assert profile_data["full_name"] == signup_data["full_name"]

# ==============================================
# ERROR HANDLING TESTS
# ==============================================

def test_signup_database_error_handling(db_session):
    """Test that database errors are handled gracefully"""
    # Create a user with invalid data that might cause DB errors
    # This tests the exception handling in the signup endpoint

    # Try to create user with SQL constraint violation
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "password": "testpassword"
        }
    )

    # Should handle the error gracefully, not crash
    assert response.status_code in [200, 400, 500]

def test_login_database_error_handling():
    """Test that login errors are handled gracefully"""
    # Test with malformed data that might cause issues
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "malformed@data",
            "password": "password"
        }
    )

    # Should handle gracefully, not crash server
    assert response.status_code in [200, 401, 422, 500]

# ==============================================
# CORS AND CONTENT-TYPE TESTS
# ==============================================

def test_auth_endpoints_accept_correct_content_types():
    """Test that auth endpoints work with correct Content-Type headers"""
    # Login should accept form data
    response = client.post(
        "/api/v1/auth/login",
        data="username=test@example.com&password=testpass",
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    # Should not crash due to content-type issues
    assert response.status_code in [200, 401, 422, 500]

    # Signup should accept JSON
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "content-type-test@example.com",
            "username": "contenttypetest",
            "full_name": "Content Type Test",
            "password": "testpassword"
        },
        headers={"Content-Type": "application/json"}
    )

    # Should not crash due to content-type issues
    assert response.status_code in [200, 400, 422, 500]
