"""
Standalone Verification & Demonstration Script for NovaCart Support Assistant.
Tests 6 diverse customer queries covering routine FAQs and strict escalation triggers.
"""
import sys
import json

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from support_assistant.pipeline import SupportAssistant


SAMPLE_QUERIES = [
    {
        "id": "DEMO-01",
        "description": "Routine Return Window Query (Standard Self-Service)",
        "query": "What is your return policy and how many days do I have to return an unused product?"
    },
    {
        "id": "DEMO-02",
        "description": "Express Delivery Inquiry (Standard Self-Service)",
        "query": "How fast is express shipping if I place my order before 2:00 PM today?"
    },
    {
        "id": "DEMO-03",
        "description": "Account Compromise / Security Incident (Critical Escalation)",
        "query": "Help! Someone hacked into my account and changed my password! I see unauthorized transactions!"
    },
    {
        "id": "DEMO-04",
        "description": "High-Value Refund Request > ₹5,000 (Billing Escalation)",
        "query": "I bought a luxury laptop package for ₹18,500 and want a full refund back to my card."
    },
    {
        "id": "DEMO-05",
        "description": "Duplicate Billing / Double Charge (Billing Escalation)",
        "query": "I noticed a duplicate charge on my credit card for order #4092. The bank UTR is HDFC98234120. Please refund the extra charge."
    },
    {
        "id": "DEMO-06",
        "description": "Persistent Technical Troubleshooting Failure (Tier-2 Escalation)",
        "query": "I am getting error ERR-401. I already tried clearing my browser cache and app data as recommended, but it's still not working."
    }
]

def run_demo():
    print("=" * 80)
    print(" NovaCart AI Support Assistant -- Pipeline Smoke Test & Demonstration")
    print("=" * 80)

    assistant = SupportAssistant()

    for item in SAMPLE_QUERIES:
        print(f"\n>> [{item['id']}] {item['description']}")
        print(f"  Query: \"{item['query']}\"")
        ticket = assistant.handle_query(item["query"], session_id=f"demo-sess-{item['id']}")

        print(f"  -- Ticket ID: {ticket.ticket_id}")
        print(f"  -- Primary Intent: {ticket.primary_intent} | Sentiment: {ticket.sentiment} | Urgency: {ticket.urgency}")
        print(f"  -- Escalated: {'[ESCALATED]' if ticket.escalate else '[RESOLVED BY AI]'} | Priority: {ticket.priority.upper()} | Assigned Team: {ticket.assigned_team}")
        if ticket.escalation_reason:
            print(f"  -- Escalation Reason: {ticket.escalation_reason}")
        print(f"  -- Cited Documents: {', '.join(ticket.retrieved_doc_titles)}")
        print(f"  -- AI Response:\n     {ticket.ai_suggested_response}\n")
        print("-" * 80)

if __name__ == "__main__":
    run_demo()

