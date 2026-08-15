"""
Query Endpoint for Customer Interactions.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Ticket
from app.schemas import QueryRequest, QueryResponse, TicketResponse
from support_assistant.pipeline import SupportAssistant

router = APIRouter(prefix="/api", tags=["Query"])

# Initialize support assistant singleton
assistant_pipeline = SupportAssistant()

@router.post("/query", response_model=QueryResponse)
def handle_customer_query(
    request: QueryRequest,
    db: Session = Depends(get_db)
):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be empty.")

    # Process query through support pipeline
    support_ticket = assistant_pipeline.handle_query(
        query=request.message,
        session_id=request.session_id
    )

    # Save to database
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
        status=support_ticket.status,
        agent_notes=support_ticket.agent_notes,
        assigned_agent=support_ticket.assigned_agent
    )

    try:
        db.add(db_ticket)
        db.commit()
        db.refresh(db_ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error saving ticket: {str(e)}")

    ticket_response = TicketResponse.model_validate(db_ticket)

    notice_text = (
        "This request has been flagged for a specialist -- our team will follow up shortly."
        if support_ticket.escalate
        else None
    )

    return QueryResponse(
        ticket=ticket_response,
        response_text=support_ticket.ai_suggested_response,
        escalate=support_ticket.escalate,
        session_id=support_ticket.session_id,
        is_safe_notice=support_ticket.escalate,
        notice_text=notice_text
    )
