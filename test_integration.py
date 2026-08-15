"""
End-to-End API Integration Test Suite for NovaCart Support System.
Uses FastAPI TestClient to test all endpoints and business rules.
"""
import sys
import os
from fastapi.testclient import TestClient

# Ensure app path is in sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(current_dir, "backend")
for p in [current_dir, backend_dir]:
    if p not in sys.path:
        sys.path.insert(0, p)

from backend.app.main import app
from backend.app.database import init_db
from backend.seed import seed_database

client = TestClient(app)

def test_full_pipeline_and_api():
    print(">> Setting up test environment and seeding database...")
    init_db()
    seed_database()

    print("\n[TEST 1] Checking Health Endpoint GET /api/health...")
    health_resp = client.get("/api/health")
    assert health_resp.status_code == 200, f"Health check failed: {health_resp.text}"
    health_data = health_resp.json()
    assert health_data["status"] == "ok"
    assert health_data["database"] in ["healthy", "connected"]
    print("✓ Health check PASSED")

    # Obtain JWT Auth token for protected endpoints
    login_resp = client.post("/api/auth/login", json={
        "email": "agent@novacart.com",
        "password": "password123"
    })
    assert login_resp.status_code == 200
    auth_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    print("\n[TEST 2] Testing Routine Query POST /api/query (Return Policy)...")
    query_resp = client.post("/api/query", json={
        "message": "What is the return policy window for items?",
        "session_id": "test-session-001"
    })
    assert query_resp.status_code == 200, f"Query failed: {query_resp.text}"
    data = query_resp.json()
    assert data["ticket"]["escalate"] is False
    assert "14-day" in data["ai_response"]
    assert data["ticket"]["priority"] == "low"
    assert data["ticket"]["assigned_team"] == "General Customer Care"
    print(f"✓ Routine query PASSED: Ticket ID {data['ticket']['ticket_id']}")

    print("\n[TEST 3] Testing Critical Security Escalation POST /api/query...")
    sec_resp = client.post("/api/query", json={
        "message": "My account was hacked and unauthorized purchases were made! Help!",
        "session_id": "test-session-002"
    })
    assert sec_resp.status_code == 200
    sec_data = sec_resp.json()
    assert sec_data["ticket"]["escalate"] is True
    assert sec_data["ticket"]["priority"] == "critical"
    assert sec_data["ticket"]["assigned_team"] == "Security Operations"
    assert "Rule 2" in (sec_data["ticket"]["escalation_reason"] or "")
    print(f"✓ Security escalation PASSED: Ticket ID {sec_data['ticket']['ticket_id']}")

    print("\n[TEST 4] Testing High-Value Refund Escalation POST /api/query...")
    refund_resp = client.post("/api/query", json={
        "message": "I want a refund for my ₹15,000 order #9923.",
        "session_id": "test-session-003"
    })
    assert refund_resp.status_code == 200
    refund_data = refund_resp.json()
    assert refund_data["ticket"]["escalate"] is True
    assert refund_data["ticket"]["priority"] == "high"
    assert refund_data["ticket"]["assigned_team"] == "Billing Support"
    print(f"✓ High-value refund escalation PASSED: Ticket ID {refund_data['ticket']['ticket_id']}")

    print("\n[TEST 5] Testing Ticket Listing GET /api/tickets...")
    list_resp = client.get("/api/tickets?limit=20", headers=auth_headers)
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert list_data["total"] >= 6
    assert len(list_data["tickets"]) >= 6
    print(f"✓ Ticket listing PASSED: Found {list_data['total']} tickets in database")

    print("\n[TEST 6] Testing Ticket Filtering by Status GET /api/tickets?status=escalated...")
    filt_resp = client.get("/api/tickets?status=escalated", headers=auth_headers)
    assert filt_resp.status_code == 200
    filt_data = filt_resp.json()
    for t in filt_data["tickets"]:
        assert t["status"] == "escalated"
    print(f"✓ Status filtering PASSED: {len(filt_data['tickets'])} escalated tickets found")

    print("\n[TEST 7] Testing Single Ticket Fetch GET /api/tickets/{id}...")
    sample_id = list_data["tickets"][0]["ticket_id"]
    get_resp = client.get(f"/api/tickets/{sample_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["ticket_id"] == sample_id
    print(f"✓ Single ticket fetch PASSED for {sample_id}")

    print("\n[TEST 8] Testing Agent Note Appending POST /api/tickets/{id}/notes...")
    note_resp = client.post(f"/api/tickets/{sample_id}/notes", json={
        "note": "Verified customer identity and approved escalation.",
        "agent_name": "Senior Agent John"
    }, headers=auth_headers)
    assert note_resp.status_code == 200
    updated_ticket = note_resp.json()
    assert "Senior Agent John" in updated_ticket["agent_notes"]
    print(f"✓ Note appending PASSED: Note successfully added")

    print("\n[TEST 9] Testing Ticket Status Update PATCH /api/tickets/{id}...")
    patch_resp = client.patch(f"/api/tickets/{sample_id}", json={
        "status": "resolved",
        "assigned_agent": "Senior Agent John"
    }, headers=auth_headers)
    assert patch_resp.status_code == 200
    resolved_ticket = patch_resp.json()
    assert resolved_ticket["status"] == "resolved"
    assert resolved_ticket["assigned_agent"] == "Senior Agent John"
    print(f"✓ Ticket patch PASSED: Status updated to 'resolved'")

    print("\n[TEST 10] Testing Analytics Endpoint GET /api/analytics...")
    analytics_resp = client.get("/api/analytics", headers=auth_headers)
    assert analytics_resp.status_code == 200
    analytics_data = analytics_resp.json()
    assert "total_tickets" in analytics_data
    assert "priority_counts" in analytics_data
    assert "status_counts" in analytics_data
    assert analytics_data["total_tickets"] >= 6
    print(f"✓ Analytics PASSED: Total tickets = {analytics_data['total_tickets']}")

    print("\n" + "=" * 60)
    print(" 🎉 ALL 10 INTEGRATION TESTS COMPLETED SUCCESSFULLY! 🎉")
    print("=" * 60)

if __name__ == "__main__":
    test_full_pipeline_and_api()
