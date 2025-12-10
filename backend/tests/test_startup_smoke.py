# backend/tests/test_startup_smoke.py
from fastapi import FastAPI
from fastapi.testclient import TestClient

def test_auth_router_startup_and_endpoints():
    try:
        from app.api.v1.endpoints.auth import router
    except Exception as e:
        assert False, f"Importing auth router failed: {e}"

    app = FastAPI()
    app.include_router(router, prefix="/auth")
    client = TestClient(app)
    resp_signup = client.post("/auth/signup", json={})
    resp_login = client.post("/auth/login", data={})
    assert resp_signup.status_code == 422
    assert resp_login.status_code == 422
