"""
Support Ticket Data Structures and Generator for NovaCart Assistant.
"""
import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any

@dataclass
class SupportTicket:
    ticket_id: str
    session_id: str
    created_at: str
    customer_query: str
    primary_intent: str
    matched_intents: List[str]
    sentiment: str
    urgency: str
    confidence_score: float
    retrieved_doc_ids: List[str]
    retrieved_doc_titles: List[str]
    ai_suggested_response: str
    escalate: bool
    priority: str
    escalation_reason: Optional[str]
    assigned_team: str
    status: str  # "open", "escalated", "resolved_by_ai", "in_progress", "resolved"
    updated_at: Optional[str] = None
    agent_notes: Optional[str] = None
    assigned_agent: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

def generate_ticket_id() -> str:
    """Generate a clean ticket ID like NC-849201."""
    short_uuid = uuid.uuid4().hex[:6].upper()
    return f"NC-{short_uuid}"

def create_support_ticket(
    session_id: str,
    customer_query: str,
    primary_intent: str,
    matched_intents: List[str],
    sentiment: str,
    urgency: str,
    confidence_score: float,
    retrieved_doc_ids: List[str],
    retrieved_doc_titles: List[str],
    ai_suggested_response: str,
    escalate: bool,
    priority: str,
    escalation_reason: Optional[str],
    assigned_team: str,
    ticket_id: Optional[str] = None
) -> SupportTicket:
    now_iso = datetime.now(timezone.utc).isoformat()
    status = "escalated" if escalate else "resolved_by_ai"

    return SupportTicket(
        ticket_id=ticket_id or generate_ticket_id(),
        session_id=session_id,
        created_at=now_iso,
        customer_query=customer_query,
        primary_intent=primary_intent,
        matched_intents=matched_intents,
        sentiment=sentiment,
        urgency=urgency,
        confidence_score=confidence_score,
        retrieved_doc_ids=retrieved_doc_ids,
        retrieved_doc_titles=retrieved_doc_titles,
        ai_suggested_response=ai_suggested_response,
        escalate=escalate,
        priority=priority,
        escalation_reason=escalation_reason,
        assigned_team=assigned_team,
        status=status,
        updated_at=now_iso,
        agent_notes=None,
        assigned_agent=None
    )
