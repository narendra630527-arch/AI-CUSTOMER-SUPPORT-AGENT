"""
End-to-End HTTP Integration Test Script (Phase 6).
Sends HTTP requests directly to the FastAPI server, tests routine vs escalation routing,
and verifies tickets in the dashboard ticket queue.
"""
import sys
import time
import threading
import requests
import uvicorn

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from app.main import app
from seed_db import seed

API_BASE = "http://127.0.0.1:8000"

def start_server_in_thread():
    """Start uvicorn server in a background daemon thread for testing."""
    config = uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    return server, thread

def wait_for_server(max_retries=15):
    """Wait for server to be responsive on HTTP."""
    for _ in range(max_retries):
        try:
            res = requests.get(f"{API_BASE}/api/health", timeout=1.0)
            if res.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(0.4)
    return False

def run_e2e_http_tests():
    print("=" * 80)
    print(" PHASE 6 END-TO-END HTTP INTEGRATION & SMOKE TEST")
    print("=" * 80)

    # Reseed database first
    seed()

    # Check if server is already running or start one
    is_running = False
    try:
        res = requests.get(f"{API_BASE}/api/health", timeout=0.5)
        if res.status_code == 200:
            is_running = True
            print(">> Detected active FastAPI backend server on port 8000.")
    except requests.exceptions.RequestException:
        pass

    if not is_running:
        print(">> Starting local FastAPI server in background thread on http://127.0.0.1:8000...")
        start_server_in_thread()
        if not wait_for_server():
            print("ERROR: Could not connect to backend server on port 8000.")
            sys.exit(1)
        print(">> Server successfully started and responding to HTTP requests!")

    # 1. Test Health Endpoint
    print("\n▶ [STEP 1] Health Check via HTTP GET /api/health")
    health_res = requests.get(f"{API_BASE}/api/health")
    assert health_res.status_code == 200
    print(f"  Response: {health_res.json()}")
    assert health_res.json()["status"] == "ok"
    print("  ✓ Health Check Passed")

    # 2. Test Routine Query -> escalate: False
    print("\n▶ [STEP 2] Routine Query via HTTP POST /api/query (Return Policy)")
    routine_payload = {
        "message": "What is the return window for unused products?",
        "session_id": "http-test-sess-001"
    }
    r_res = requests.post(f"{API_BASE}/api/query", json=routine_payload)
    assert r_res.status_code == 200
    r_data = r_res.json()
    routine_ticket = r_data["ticket"]
    print(f"  Created Ticket ID: {routine_ticket['ticket_id']}")
    print(f"  Escalate Flag: {routine_ticket['escalate']} (Expected: False)")
    print(f"  AI Response: {r_data['ai_response']}")
    assert routine_ticket["escalate"] is False
    assert routine_ticket["priority"] == "low"
    assert "14-day" in r_data["ai_response"]
    print("  ✓ Routine query correctly returned escalate: False")

    # 3. Test Problem/Security Query -> escalate: True
    print("\n▶ [STEP 3] Problem Query via HTTP POST /api/query (Security Breach)")
    sec_payload = {
        "message": "My account was hacked and unauthorized transactions occurred!",
        "session_id": "http-test-sess-002"
    }
    s_res = requests.post(f"{API_BASE}/api/query", json=sec_payload)
    assert s_res.status_code == 200
    s_data = s_res.json()
    sec_ticket = s_data["ticket"]
    print(f"  Created Ticket ID: {sec_ticket['ticket_id']}")
    print(f"  Escalate Flag: {sec_ticket['escalate']} (Expected: True)")
    print(f"  Priority: {sec_ticket['priority'].upper()} | Assigned Team: {sec_ticket['assigned_team']}")
    print(f"  Escalation Reason: {sec_ticket['escalation_reason']}")
    assert sec_ticket["escalate"] is True
    assert sec_ticket["priority"] == "critical"
    assert sec_ticket["assigned_team"] == "Security Operations"
    print("  ✓ Problem query correctly returned escalate: True")

    # Obtain JWT Auth token for protected endpoints
    login_res = requests.post(f"{API_BASE}/api/auth/login", json={
        "email": "agent@novacart.com",
        "password": "password123"
    })
    auth_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"} if login_res.status_code == 200 else {}

    # 4. Check Dashboard Ticket List reflects both newly created tickets
    print("\n▶ [STEP 4] Verify Dashboard GET /api/tickets reflects new cases")
    list_res = requests.get(f"{API_BASE}/api/tickets?limit=50", headers=auth_headers)
    assert list_res.status_code == 200
    list_data = list_res.json()
    all_ticket_ids = [t["ticket_id"] for t in list_data["tickets"]]
    print(f"  Total Tickets in Dashboard Queue: {list_data['total']}")
    print(f"  Checking presence of Routine Ticket {routine_ticket['ticket_id']}...")
    assert routine_ticket["ticket_id"] in all_ticket_ids
    print(f"  Checking presence of Critical Ticket {sec_ticket['ticket_id']}...")
    assert sec_ticket["ticket_id"] in all_ticket_ids
    print("  ✓ Dashboard GET /api/tickets successfully reflects all new tickets!")

    # 5. Test Agent Note Appending via HTTP
    print("\n▶ [STEP 5] Agent Note Appending via HTTP POST /api/tickets/{id}/notes")
    note_payload = {
        "note": "Verified customer security logs. Resetting session credentials.",
        "agent_name": "Sarah Jenkins (Security Ops)"
    }
    note_res = requests.post(f"{API_BASE}/api/tickets/{sec_ticket['ticket_id']}/notes", json=note_payload, headers=auth_headers)
    assert note_res.status_code == 200
    updated_sec_ticket = note_res.json()
    assert "Resetting session credentials" in updated_sec_ticket["agent_notes"]
    print(f"  ✓ Agent note appended successfully to Ticket {sec_ticket['ticket_id']}")

    print("\n" + "=" * 80)
    print(" 🎉 ALL PHASE 6 END-TO-END HTTP INTEGRATION TESTS PASSED! 🎉")
    print("=" * 80)

if __name__ == "__main__":
    run_e2e_http_tests()
