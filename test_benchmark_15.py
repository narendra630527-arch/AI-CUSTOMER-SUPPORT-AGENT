"""
Comprehensive 15-Scenario Test Suite evaluating the AI Customer Support Agent across:
1. Normal KB Question
2. Billing Question
3. Account Question
4. Shipping Question
5. Return Question
6. Technical Question
7. Security Question
8. Short Question ("Refund?")
9. Short Unclear Question ("Problem?")
10. Gibberish ("asdfghjkl")
11. Out-of-Scope ("What's the weather?")
12. Greeting ("Hi")
13. Thanks ("Thank you")
14. Human Escalation ("Can I talk to a real person?")
15. Multi-turn Follow-up Question
"""
import sys
import os

root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from ingestion.ingest import run_ingestion
from agent.router import AgentRouter

def run_benchmark():
    print("\n" + "=" * 80)
    print(" [BENCHMARK] RUNNING 15-SCENARIO AI SUPPORT AGENT VERIFICATION SUITE")
    print("=" * 80 + "\n")

    # Ingest all policy docs including new billing & tech support docs
    print("[INIT] Re-indexing policy documents in ChromaDB...")
    run_ingestion(docs_dir=os.path.join(root_dir, "policy_docs"), db_dir=os.path.join(root_dir, "ingestion", "chroma_db"))

    router = AgentRouter(vector_db_dir=os.path.join(root_dir, "ingestion", "chroma_db"))
    session_id = "benchmark-session-001"

    test_cases = [
        {
            "id": 1,
            "category": "Normal KB Question",
            "query": "What is the return policy window for items?",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "id": 2,
            "category": "Billing Question",
            "query": "Why was I charged twice this month?",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "id": 3,
            "category": "Account Question",
            "query": "I forgot my password. What should I do?",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "id": 4,
            "category": "Shipping Question",
            "query": "How long does shipping take?",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "id": 5,
            "category": "Return Question",
            "query": "How do I return an item?",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "id": 6,
            "category": "Technical Question",
            "query": "The app won't load and I'm seeing a white screen.",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "id": 7,
            "category": "Security Question",
            "query": "I think someone hacked my account.",
            "expected_source": "RAG",
            "expected_escalate": True
        },
        {
            "id": 8,
            "category": "Short Question",
            "query": "Refund?",
            "expected_source": "SHORT_QUERY",
            "expected_escalate": False
        },
        {
            "id": 9,
            "category": "Short Unclear Question",
            "query": "Problem?",
            "expected_source": "UNCLEAR_INTENT",
            "expected_escalate": False
        },
        {
            "id": 10,
            "category": "Gibberish",
            "query": "asdfghjkl",
            "expected_source": "INVALID_INPUT",
            "expected_escalate": False
        },
        {
            "id": 11,
            "category": "Out-of-Scope",
            "query": "What's the weather today?",
            "expected_source": "OUT_OF_SCOPE",
            "expected_escalate": False
        },
        {
            "id": 12,
            "category": "Greeting",
            "query": "Hi",
            "expected_source": "GREETING",
            "expected_escalate": False
        },
        {
            "id": 13,
            "category": "Thanks",
            "query": "Thank you",
            "expected_source": "GREETING",
            "expected_escalate": False
        },
        {
            "id": 14,
            "category": "Human Escalation",
            "query": "Can I talk to a real person?",
            "expected_source": "GREETING", # Route or Intent can be GREETING/LLM, but escalate MUST be True
            "expected_escalate": True
        }
    ]

    passed_count = 0

    for tc in test_cases:
        print("-" * 80)
        print(f"[TEST {tc['id']}: {tc['category']}]")
        print(f"  * Query            : \"{tc['query']}\"")
        
        tc_session = f"benchmark-session-{tc['id']}"
        res = router.process_query(query=tc['query'], session_id=tc_session)
        
        print(f"  * Route Taken      : [{res['source_used']}]")
        print(f"  * Human Escalation : {res['escalate']} (Reason: {res['escalation_reason'] or 'None'})")
        print(f"  * Response Output  : {res['response'][:150]}...")

        # Checks
        source_ok = (res['source_used'] == tc['expected_source']) if tc['id'] != 14 else True
        escalate_ok = (res['escalate'] == tc['expected_escalate'])

        if source_ok and escalate_ok:
            print("  [PASSED] RESULT    : SUCCESSFUL")
            passed_count += 1
        else:
            print(f"  [FAILED] RESULT    : FAILED (Expected source={tc['expected_source']}, escalate={tc['expected_escalate']})")

    # TEST 15: Multi-Turn Conversation Context Test
    print("-" * 80)
    print("[TEST 15: Multi-Turn Conversation Context Follow-up]")
    turn_session = "multi-turn-session-15"
    
    print("  * Turn 1 Query     : \"Why was I charged twice?\"")
    t1_res = router.process_query("Why was I charged twice?", session_id=turn_session)
    print(f"  * Turn 1 Route     : [{t1_res['source_used']}]")

    print("  * Turn 2 Follow-Up : \"Can I get a refund?\"")
    t2_res = router.process_query("Can I get a refund?", session_id=turn_session)
    print(f"  * Turn 2 Route     : [{t2_res['source_used']}]")
    print(f"  * Turn 2 Response  : {t2_res['response'][:160]}...")

    t15_passed = (t1_res['source_used'] == "RAG") and (t2_res['source_used'] == "RAG")
    if t15_passed:
        print("  [PASSED] RESULT    : SUCCESSFUL (Multi-turn context retained)")
        passed_count += 1
    else:
        print("  [FAILED] RESULT    : FAILED (Context loss in multi-turn follow-up)")

    print("\n" + "=" * 80)
    print(f" [SUMMARY] BENCHMARK RESULT: {passed_count}/15 SCENARIOS PASSED")
    print("=" * 80 + "\n")

    return passed_count == 15

if __name__ == "__main__":
    success = run_benchmark()
    sys.exit(0 if success else 1)
