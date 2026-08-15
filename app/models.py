"""
SQLAlchemy Models for NovaCart Support (Phase 2).
"""
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Boolean, Float, JSON
from app.database import Base

class Ticket(Base):
    __tablename__ = "tickets"

    ticket_id = Column(String(64), primary_key=True, index=True)
    session_id = Column(String(128), index=True, nullable=False)
    created_at = Column(String(64), nullable=False, default=lambda: datetime.now(timezone.utc).isoformat())
    updated_at = Column(String(64), nullable=False, default=lambda: datetime.now(timezone.utc).isoformat())
    
    customer_query = Column(Text, nullable=False)
    primary_intent = Column(String(64), index=True, nullable=False)
    matched_intents = Column(JSON, nullable=False, default=list)
    sentiment = Column(String(32), nullable=False, default="neutral")
    urgency = Column(String(32), nullable=False, default="low")
    confidence_score = Column(Float, nullable=False, default=0.8)
    
    retrieved_doc_ids = Column(JSON, nullable=False, default=list)
    retrieved_doc_titles = Column(JSON, nullable=False, default=list)
    ai_suggested_response = Column(Text, nullable=False)
    
    escalate = Column(Boolean, index=True, nullable=False, default=False)
    priority = Column(String(32), index=True, nullable=False, default="low")
    escalation_reason = Column(Text, nullable=True)
    assigned_team = Column(String(64), index=True, nullable=False, default="General Customer Care")
    
    status = Column(String(32), index=True, nullable=False, default="open")
    agent_notes = Column(Text, nullable=True)
    assigned_agent = Column(String(64), nullable=True)

    def to_dict(self):
        return {
            "ticket_id": self.ticket_id,
            "session_id": self.session_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "customer_query": self.customer_query,
            "primary_intent": self.primary_intent,
            "matched_intents": self.matched_intents or [],
            "sentiment": self.sentiment,
            "urgency": self.urgency,
            "confidence_score": self.confidence_score,
            "retrieved_doc_ids": self.retrieved_doc_ids or [],
            "retrieved_doc_titles": self.retrieved_doc_titles or [],
            "ai_suggested_response": self.ai_suggested_response,
            "escalate": self.escalate,
            "priority": self.priority,
            "escalation_reason": self.escalation_reason,
            "assigned_team": self.assigned_team,
            "status": self.status,
            "agent_notes": self.agent_notes,
            "assigned_agent": self.assigned_agent
        }
