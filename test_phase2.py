"""
Phase 2 Verification Script.
Tests all Phase 2 persistent database endpoints, pagination, and note appending.
"""
import sys
import json

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient
from app.main import app
from seed_db import seed

client = TestClient(app)

def run_phase2_tests():
    print("=" * 80)
    print(" PHASE 2 DATABASE PERSISTENCE & MIGRATION VERIFICATION")
    print("=" * 80)

    # 0. Reseed database
    seed()

    # 1. Health check with database connection probe
    print("\n▶ 1. GET /api/health (Database Connectivity)")
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    print(f"  Status: {res.status_code} | Database: {data['database']}")
    assert data["database"] == "connected"
    print("  ✓ Database Health Check Passed")

    # Obtain JWT Auth token for protected endpoints
    login_res = client.post("/api/auth/login", json={
        "email": "agent@novacart.com",
        "password": "password123"
    })
    auth_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"} if login_res.status_code == 200 else {}

    # 2. List tickets with pagination
    print("\n▶ 2. GET /api/tickets (Paginated Ticket Listing)")
    res = client.get("/api/tickets?limit=50&offset=0", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    print(f"  Total Tickets in DB: {data['total']}")
    print(f"  Returned Tickets Count: {len(data['tickets'])} (limit: {data['limit']}, offset: {data['offset']})")
    assert data["total"] == 6
    assert len(data["tickets"]) == 6
    print("  ✓ Paginated Ticket Listing Passed")

    # 3. Test pagination limit & offset
    print("\n▶ 3. GET /api/tickets?limit=2&offset=2 (Pagination Slice)")
    res = client.get("/api/tickets?limit=2&offset=2", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    print(f"  Total: {data['total']} | Returned: {len(data['tickets'])} | Offset: {data['offset']}")
    assert data["total"] == 6
    assert len(data["tickets"]) == 2
    assert data["offset"] == 2
    print("  ✓ Pagination Slice Passed")

    # 4. Filter by status in DB
    print("\n▶ 4. GET /api/tickets?status=in_progress (Database Filtering)")
    res = client.get("/api/tickets?status=in_progress", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    print(f"  In-Progress Tickets found: {data['total']}")
    for t in data["tickets"]:
        assert t["status"] == "in_progress"
    print("  ✓ Database Status Filtering Passed")

    # 5. Fetch single ticket from DB
    print("\n▶ 5. GET /api/tickets/NC-10003 (Fetch Single Ticket from DB)")
    res = client.get("/api/tickets/NC-10003", headers=auth_headers)
    assert res.status_code == 200
    ticket = res.json()
    print(f"  Fetched Ticket: {ticket['ticket_id']} | Priority: {ticket['priority']} | Team: {ticket['assigned_team']}")
    print(f"  Agent Notes: {ticket['agent_notes']}")
    assert ticket["ticket_id"] == "NC-10003"
    assert ticket["priority"] == "critical"
    print("  ✓ Single Ticket Lookup from DB Passed")

    # 6. Append note without overwriting (POST /api/tickets/{id}/notes)
    print("\n▶ 6. POST /api/tickets/NC-10003/notes (Append Agent Note)")
    note_payload = {
        "note": "Customer contacted via verified phone. Confirmed unauthorized access.",
        "agent_name": "Sarah Jenkins"
    }
    res = client.post("/api/tickets/NC-10003/notes", json=note_payload, headers=auth_headers)
    assert res.status_code == 200
    updated_ticket = res.json()
    print(f"  Updated Notes:\n{updated_ticket['agent_notes']}")
    assert "Confirmed unauthorized access" in updated_ticket["agent_notes"]
    assert "Emergency account lock triggered" in updated_ticket["agent_notes"]  # Prior note preserved!
    print("  ✓ Append Note without Overwrite Passed")

    # 7. Update status via PATCH /api/tickets/{id}
    print("\n▶ 7. PATCH /api/tickets/NC-10003 (Mark Resolved in DB)")
    patch_payload = {
        "status": "resolved",
        "assigned_agent": "Sarah Jenkins"
    }
    res = client.patch("/api/tickets/NC-10003", json=patch_payload, headers=auth_headers)
    assert res.status_code == 200
    resolved_ticket = res.json()
    print(f"  New Status: {resolved_ticket['status']} | Escalate: {resolved_ticket['escalate']}")
    assert resolved_ticket["status"] == "resolved"
    assert resolved_ticket["escalate"] is False
    print("  ✓ Ticket Update (PATCH) in DB Passed")

    # 8. Create new ticket via POST /api/query and confirm DB persistence
    print("\n▶ 8. POST /api/query (Save new query into real DB)")
    query_payload = {
        "message": "Can I cancel my order #8841? It was placed 30 minutes ago.",
        "session_id": "sess-live-test"
    }
    res = client.post("/api/query", json=query_payload)
    assert res.status_code == 200
    q_data = res.json()
    new_ticket_id = q_data["ticket"]["ticket_id"]
    print(f"  Created new Ticket in DB: {new_ticket_id}")
    print(f"  AI Response: {q_data['ai_response']}")

    # Confirm newly created ticket is in database via GET
    res_check = client.get(f"/api/tickets/{new_ticket_id}", headers=auth_headers)
    assert res_check.status_code == 200
    assert res_check.json()["customer_query"] == query_payload["message"]
    print(f"  ✓ Confirmed Ticket {new_ticket_id} persisted in SQLite DB")

    print("\n" + "=" * 80)
    print(" ALL PHASE 2 DATABASE & PERSISTENCE TESTS PASSED! ")
    print("=" * 80)

if __name__ == "__main__":
    run_phase2_tests()
