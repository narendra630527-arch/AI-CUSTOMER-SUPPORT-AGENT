"""
Database Seeding Script for NovaCart Support System.
Populates initial sample tickets representing routine and escalation scenarios.
"""
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
for p in [root_dir, current_dir]:
    if p not in sys.path:
        sys.path.insert(0, p)

from app.database import SessionLocal, init_db
from app.models import Ticket
from support_assistant.pipeline import SupportAssistant
from demo import SAMPLE_QUERIES

def seed_database():
    print(">> Initializing database tables...")
    init_db()

    db = SessionLocal()
    try:
        # Check existing count
        existing_count = db.query(Ticket).count()
        if existing_count > 0:
            print(f">> Database already contains {existing_count} tickets. Clearing old seed records...")
            db.query(Ticket).delete()
            db.commit()

        print(">> Seeding sample tickets into database...")
        assistant = SupportAssistant()

        for item in SAMPLE_QUERIES:
            ticket_id = f"NC-{item['id'].replace('DEMO-', '100')}"
            support_ticket = assistant.handle_query(
                query=item["query"],
                session_id=f"seed-session-{item['id']}",
                ticket_id=ticket_id
            )

            # Add sample agent notes for realistic data
            sample_notes = None
            assigned_agent = None
            status = support_ticket.status

            if support_ticket.priority == "critical":
                sample_notes = "[2026-08-11 08:30:00 UTC - System]: Emergency account lock triggered. Awaiting 2FA verification from customer."
                assigned_agent = "Sarah Jenkins (Security Ops)"
                status = "in_progress"
            elif support_ticket.priority == "high" and "Billing" in support_ticket.assigned_team:
                sample_notes = "[2026-08-11 08:35:12 UTC - Marcus Vance]: Bank transaction logs verified. Forwarding for supervisor approval."
                assigned_agent = "Marcus Vance (Billing)"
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

        db.commit()
        print(f">> Successfully seeded {len(SAMPLE_QUERIES)} sample tickets!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
