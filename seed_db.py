"""
Database Seeding Script for Phase 2.
Populates SQLite database with the 6 sample tickets from demo.py.
"""
import sys
import os

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# Ensure root directory is in sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from app.database import SessionLocal, init_db
from app.models import Ticket
from support_assistant.pipeline import SupportAssistant
from demo import SAMPLE_QUERIES

def seed():
    print("=" * 80)
    print(" SEEDING DATABASE WITH SAMPLE TICKETS (PHASE 2)")
    print("=" * 80)

    init_db()
    db = SessionLocal()

    try:
        # Clear existing tickets to avoid duplicates
        existing = db.query(Ticket).count()
        if existing > 0:
            print(f"Clearing {existing} existing tickets...")
            db.query(Ticket).delete()
            db.commit()

        assistant = SupportAssistant()

        print(f"Seeding {len(SAMPLE_QUERIES)} sample tickets from demo.py...")
        for i, item in enumerate(SAMPLE_QUERIES, 1):
            ticket_id = f"NC-{item['id'].replace('DEMO-', '100')}"
            support_ticket = assistant.handle_query(
                query=item["query"],
                session_id=f"seed-sess-{item['id']}",
                ticket_id=ticket_id
            )

            # Sample agent notes & assigned agent for escalated cases
            sample_notes = None
            assigned_agent = None
            status = support_ticket.status

            if support_ticket.priority == "critical":
                sample_notes = "[2026-08-11 08:30:00 UTC - System]: Emergency account lock triggered. Awaiting 2FA verification from customer."
                assigned_agent = "Sarah Jenkins"
                status = "in_progress"
            elif support_ticket.priority == "high" and "Billing" in support_ticket.assigned_team:
                sample_notes = "[2026-08-11 08:35:12 UTC - Marcus Vance]: Bank transaction logs verified. Forwarding for supervisor approval."
                assigned_agent = "Marcus Vance"
                status = "in_progress"

            db_ticket = Ticket(
                ticket_id=support_ticket.ticket_id,
                session_id=support_ticket.session_id,
                created_at=support_ticket.created_at,
                updated_at=support_ticket.updated_at or support_ticket.created_at,
                customer_query=support_ticket.customer_query,
                primary_intent=support_ticket.primary_intent,
                matched_intents=support_ticket.matched_intents,
                sentiment=support_ticket.sentiment,
                urgency=support_ticket.urgency,
                confidence_score=support_ticket.confidence_score,
                retrieved_doc_ids=support_ticket.retrieved_doc_ids,
                retrieved_doc_titles=support_ticket.retrieved_doc_titles,
                ai_suggested_response=support_ticket.ai_suggested_response,
                escalate=support_ticket.escalate,
                priority=support_ticket.priority,
                escalation_reason=support_ticket.escalation_reason,
                assigned_team=support_ticket.assigned_team,
                status=status,
                agent_notes=sample_notes,
                assigned_agent=assigned_agent
            )
            db.add(db_ticket)
            print(f"  [{i}/6] Seeded Ticket {ticket_id} ({support_ticket.primary_intent}, {support_ticket.status})")

        db.commit()
        print("\n>> Successfully seeded 6 tickets into the database!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed()
