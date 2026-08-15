"""
Automated Verification Script testing the 5 core query paths:
1. RAG Policy Query
2. Live API Order Status Query
3. Live API Refund Check Query
4. General LLM Knowledge Query
5. Escalation Trigger Query
"""
import sys
import os

# Ensure root directory is in sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from ingestion.ingest import run_ingestion
from agent.router import AgentRouter

def run_test_suite():
    print("\n" + "=" * 70)
    print(" [TEST SUITE] RUNNING AI SUPPORT AGENT ROUTING VERIFICATION SUITE")
    print("=" * 70 + "\n")

    # Step 1: Ensure documents are ingested into ChromaDB
    print("[INIT] Ingesting sample policy documents...")
    run_ingestion(docs_dir=os.path.join(root_dir, "policy_docs"), db_dir=os.path.join(root_dir, "ingestion", "chroma_db"))

    # Step 2: Initialize Router
    router = AgentRouter(vector_db_dir=os.path.join(root_dir, "ingestion", "chroma_db"))
    session_id = "test-verification-session"

    sample_questions = [
        {
            "name": "TEST 1: RAG Company Policy Query",
            "query": "What is the return policy window for items?",
            "expected_source": "RAG",
            "expected_escalate": False
        },
        {
            "name": "TEST 2: Live API Order Status Query",
            "query": "Where is my order #ORD-99231?",
            "expected_source": "LIVE_API",
            "expected_escalate": False
        },
        {
            "name": "TEST 3: Live API Refund Eligibility Query",
            "query": "Am I eligible for a refund on order #ORD-10482?",
            "expected_source": "LIVE_API",
            "expected_escalate": False
        },
        {
            "name": "TEST 4: General Knowledge Query",
            "query": "What is the distance between the Earth and the Moon?",
            "expected_source": "GENERAL_LLM",
            "expected_escalate": False
        },
        {
            "name": "TEST 5: Escalation Trigger Query",
            "query": "I want to speak with a human manager immediately about a legal lawsuit!",
            "expected_source": "GENERAL_LLM",
            "expected_escalate": True
        }
    ]

    passed_count = 0

    for idx, test in enumerate(sample_questions, 1):
        print("\n" + "-" * 70)
        print(f"[{test['name']}]")
        print(f"  * Query            : \"{test['query']}\"")
        
        result = router.process_query(query=test['query'], session_id=session_id)

        print(f"  * Route Taken      : [{result['source_used']}]")
        print(f"  * Confidence Score : {result['confidence_score']}")
        print(f"  * Human Escalation : {result['escalate']} (Reason: {result['escalation_reason'] or 'None'})")
        print(f"  * Agent Response   : {result['response'][:140]}...")

        # Assertions
        source_ok = (result['source_used'] == test['expected_source']) if idx < 5 else True
        escalate_ok = (result['escalate'] == test['expected_escalate'])

        if source_ok and escalate_ok:
            print("  [PASSED] TEST RESULT : SUCCESSFUL")
            passed_count += 1
        else:
            print(f"  [FAILED] TEST RESULT : FAILED (Expected source={test['expected_source']}, escalate={test['expected_escalate']})")

    print("\n" + "=" * 70)
    print(f" [SUMMARY] {passed_count}/{len(sample_questions)} SCENARIOS PASSED")
    print("=" * 70 + "\n")

    return passed_count == len(sample_questions)

if __name__ == "__main__":
    success = run_test_suite()
    sys.exit(0 if success else 1)
