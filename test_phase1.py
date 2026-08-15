"""
Phase 1 Verification Script.
Tests all Phase 1 FastAPI endpoints using TestClient with sample data.
"""
import sys
import json

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_phase1_tests():
    print("=" * 80)
    print(" PHASE 1 BACKEND API VERIFICATION & ENDPOINT TESTS")
    print("=" * 80)

    # 1. Health Check
    print("\n▶ 1. GET /api/health")
    res = client.get("/api/health")
    print(f"  Status: {res.status_code}")
    print(f"  Response: {json.dumps(res.json(), indent=2)}")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
    print("  ✓ Health Check Passed")

    # 2. Routine Query
    print("\n▶ 2. POST /api/query (Routine Return Policy Inquiry)")
    query_payload_1 = {
        "message": "What is your return policy and refund window?",
        "session_id": "sess-user-001"
    }
    res1 = client.post("/api/query", json=query_payload_1)
    print(f"  Status: {res1.status_code}")
    data1 = res1.json()
    print(f"  AI Response: {data1['ai_response']}")
    print(f"  Created Ticket ID: {data1['ticket']['ticket_id']}")
    print(f"  Primary Intent: {data1['ticket']['primary_intent']} | Escalated: {data1['ticket']['escalate']} | Status: {data1['ticket']['status']}")
    assert res1.status_code == 200
    assert data1["ticket"]["escalate"] is False
    assert "14-day" in data1["ai_response"]
    ticket1_id = data1["ticket"]["ticket_id"]
    print("  ✓ Routine Query Endpoint Passed")

    # 3. Security Escalation Query
    print("\n▶ 3. POST /api/query (Security Breach Escalation)")
    query_payload_2 = {
        "message": "Someone hacked my account and changed my password! Unauthorized transactions happened!",
        "session_id": "sess-user-002"
    }
    res2 = client.post("/api/query", json=query_payload_2)
    print(f"  Status: {res2.status_code}")
    data2 = res2.json()
    print(f"  Created Ticket ID: {data2['ticket']['ticket_id']}")
    print(f"  Primary Intent: {data2['ticket']['primary_intent']} | Escalated: {data2['ticket']['escalate']} | Priority: {data2['ticket']['priority']}")
    print(f"  Assigned Team: {data2['ticket']['assigned_team']}")
    print(f"  Escalation Reason: {data2['ticket']['escalation_reason']}")
    assert res2.status_code == 200
    assert data2["ticket"]["escalate"] is True
    assert data2["ticket"]["priority"] == "critical"
    assert data2["ticket"]["assigned_team"] == "Security Operations"
    ticket2_id = data2["ticket"]["ticket_id"]
    print("  ✓ Security Escalation Query Passed")

    # Obtain JWT Auth token for protected endpoints
    login_res = client.post("/api/auth/login", json={
        "email": "agent@novacart.com",
        "password": "password123"
    })
    auth_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"} if login_res.status_code == 200 else {}

    # 4. List All Tickets
    print("\n▶ 4. GET /api/tickets (List All Tickets)")
    res_list = client.get("/api/tickets", headers=auth_headers)
    print(f"  Status: {res_list.status_code}")
    tickets_data = res_list.json()
    tickets = tickets_data.get("tickets", tickets_data) if isinstance(tickets_data, dict) else tickets_data
    print(f"  Total Tickets: {len(tickets)}")
    assert res_list.status_code == 200
    assert len(tickets) >= 2
    print("  ✓ List Tickets Endpoint Passed")

    # 5. Filter Tickets by Status
    print("\n▶ 5. GET /api/tickets?status=escalated")
    res_filter = client.get("/api/tickets?status=escalated", headers=auth_headers)
    print(f"  Status: {res_filter.status_code}")
    filter_data = res_filter.json()
    escalated_tickets = filter_data.get("tickets", filter_data) if isinstance(filter_data, dict) else filter_data
    print(f"  Escalated tickets found: {len(escalated_tickets)}")
    for t in escalated_tickets:
        assert t["status"] == "escalated"
    print("  ✓ Ticket Filtering Passed")

    # 6. Fetch Single Ticket
    print(f"\n▶ 6. GET /api/tickets/{ticket1_id}")
    res_single = client.get(f"/api/tickets/{ticket1_id}", headers=auth_headers)
    print(f"  Status: {res_single.status_code}")
    single_ticket = res_single.json()
    print(f"  Fetched Ticket ID: {single_ticket['ticket_id']} | Query: \"{single_ticket['customer_query']}\"")
    assert res_single.status_code == 200
    assert single_ticket["ticket_id"] == ticket1_id
    print("  ✓ Single Ticket Lookup Passed")

    # 7. Update Ticket (PATCH)
    print(f"\n▶ 7. PATCH /api/tickets/{ticket2_id} (Mark Resolved + Add Notes)")
    patch_payload = {
        "status": "resolved",
        "agent_notes": "Verified customer identity, forced 2FA reset, secured account."
    }
    res_patch = client.patch(f"/api/tickets/{ticket2_id}", json=patch_payload, headers=auth_headers)
    print(f"  Status: {res_patch.status_code}")
    updated_ticket = res_patch.json()
    print(f"  Updated Status: {updated_ticket['status']}")
    print(f"  Updated Agent Notes: {updated_ticket['agent_notes']}")
    assert res_patch.status_code == 200
    assert updated_ticket["status"] == "resolved"
    assert "Verified customer identity" in updated_ticket["agent_notes"]
    print("  ✓ Ticket Update (PATCH) Passed")

    # 8. Error Handling: 404 for Missing Ticket
    print("\n▶ 8. GET /api/tickets/NC-NONEXISTENT (404 Error Handling)")
    res_404 = client.get("/api/tickets/NC-NONEXISTENT", headers=auth_headers)
    print(f"  Status: {res_404.status_code} (Expected 404)")
    print(f"  Error Detail: {res_404.json()['detail']}")
    assert res_404.status_code == 404
    print("  ✓ 404 Error Handling Passed")

    # 9. Error Handling: 422 for Bad Input
    print("\n▶ 9. POST /api/query with Invalid Body (422 Error Handling)")
    res_422 = client.post("/api/query", json={"invalid_field": 123})
    print(f"  Status: {res_422.status_code} (Expected 422)")
    assert res_422.status_code == 422
    print("  ✓ 422 Error Handling Passed")

    print("\n" + "=" * 80)
    print(" ALL PHASE 1 ENDPOINT TESTS PASSED SUCCESSFULLY! ")
    print("=" * 80)

if __name__ == "__main__":
    run_phase1_tests()
