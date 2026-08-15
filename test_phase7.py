"""
Phase 7 Verification Script.
Tests JWT authentication, protected endpoints, rate limiting, and observability headers.
"""
import sys
import json

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient
from app.main import app
from app.rate_limiter import reset_rate_limiter
from seed_db import seed

client = TestClient(app)

def run_phase7_tests():
    print("=" * 80)
    print(" PHASE 7 AUTHENTICATION, RATE LIMITING & OBSERVABILITY VERIFICATION")
    print("=" * 80)

    # 0. Initialize & seed database
    seed()
    reset_rate_limiter()

    # 1. Observability Headers Verification
    print("\n▶ 1. Testing Observability Headers (X-Request-ID & X-Process-Time-MS)")
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    req_id = health_res.headers.get("X-Request-ID")
    proc_time = health_res.headers.get("X-Process-Time-MS")
    print(f"  X-Request-ID: {req_id}")
    print(f"  X-Process-Time-MS: {proc_time}ms")
    assert req_id is not None
    assert proc_time is not None
    print("  ✓ Observability Headers Verified")

    # 2. Public Access to Customer Query Endpoint
    print("\n▶ 2. Testing Public Access to POST /api/query (No Auth Required)")
    query_res = client.post("/api/query", json={
        "message": "What is the return window for unused items?",
        "session_id": "sess-public-test-01"
    })
    assert query_res.status_code == 200
    print(f"  Status: {query_res.status_code} (Expected 200 OK without token)")
    print(f"  AI Response: {query_res.json()['ai_response']}")
    print("  ✓ Customer Query endpoint remains public as specified")

    # 3. Unauthenticated Access to Protected Endpoints (Expect 401)
    print("\n▶ 3. Testing Unauthenticated Access to Protected Dashboard Endpoints")
    unauth_tickets_res = client.get("/api/tickets")
    print(f"  GET /api/tickets (No Token) -> Status: {unauth_tickets_res.status_code} (Expected 401)")
    assert unauth_tickets_res.status_code == 401

    unauth_analytics_res = client.get("/api/analytics")
    print(f"  GET /api/analytics (No Token) -> Status: {unauth_analytics_res.status_code} (Expected 401)")
    assert unauth_analytics_res.status_code == 401
    print("  ✓ Protected endpoints correctly block unauthenticated requests with 401")

    # 4. Agent Login Authentication
    print("\n▶ 4. Testing Operator Login POST /api/auth/login")
    login_payload = {
        "email": "agent@novacart.com",
        "password": "password123"
    }
    login_res = client.post("/api/auth/login", json=login_payload)
    assert login_res.status_code == 200
    login_data = login_res.json()
    token = login_data["access_token"]
    user = login_data["user"]
    print(f"  Login Successful! User: {user['name']} ({user['role']}, {user['team']})")
    print(f"  JWT Token Issued: {token[:30]}...")
    assert token is not None
    assert user["email"] == "agent@novacart.com"
    print("  ✓ Operator Login Passed")

    # 5. Authenticated Requests with JWT Bearer Token
    print("\n▶ 5. Testing Authenticated Access to Protected Endpoints with JWT")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # Fetch tickets
    auth_tickets_res = client.get("/api/tickets?limit=10", headers=auth_headers)
    assert auth_tickets_res.status_code == 200
    tickets_data = auth_tickets_res.json()
    print(f"  GET /api/tickets (With Token) -> Status: {auth_tickets_res.status_code} | Total: {tickets_data['total']}")
    assert tickets_data["total"] >= 6

    # Fetch analytics
    auth_analytics_res = client.get("/api/analytics", headers=auth_headers)
    assert auth_analytics_res.status_code == 200
    print(f"  GET /api/analytics (With Token) -> Status: {auth_analytics_res.status_code}")

    # Append note to ticket
    sample_id = tickets_data["tickets"][0]["ticket_id"]
    note_res = client.post(f"/api/tickets/{sample_id}/notes", json={
        "note": "Operator authenticated via JWT. Ticket reviewed.",
        "agent_name": user["name"]
    }, headers=auth_headers)
    assert note_res.status_code == 200
    print(f"  POST /api/tickets/{sample_id}/notes -> Status: {note_res.status_code}")
    print("  ✓ Authenticated Access with JWT Passed")

    # 6. Test Rate Limiting on POST /api/query
    print("\n▶ 6. Testing Rate Limiting on POST /api/query (Threshold: 20 req/min)")
    session_to_flood = "flood-test-session"
    rate_limited_hit = False

    for i in range(1, 25):
        q_res = client.post("/api/query", json={
            "message": f"Ping query #{i}",
            "session_id": session_to_flood
        })
        if q_res.status_code == 429:
            rate_limited_hit = True
            print(f"  Hit Rate Limit at Request #{i}! Status: {q_res.status_code} (Expected 429)")
            print(f"  Detail: {q_res.json()['detail']}")
            break

    assert rate_limited_hit is True
    print("  ✓ Sliding-Window Rate Limiter Passed")

    print("\n" + "=" * 80)
    print(" 🎉 ALL PHASE 7 AUTHENTICATION & DEPLOYMENT TESTS PASSED! 🎉")
    print("=" * 80)

if __name__ == "__main__":
    run_phase7_tests()
