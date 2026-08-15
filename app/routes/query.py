"""
Customer query endpoint for Phase 7 (Rate Limited & Async).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Ticket
from app.schemas import QueryRequest, QueryResponse, SupportTicketSchema
from app.rate_limiter import check_rate_limit
from support_assistant.pipeline import SupportAssistant

router = APIRouter(prefix="/api", tags=["Query"])

# Initialize pipeline instance
assistant = SupportAssistant()

@router.post("/query", response_model=QueryResponse)
async def query_support(request: QueryRequest, db: Session = Depends(get_db)):
    """
    POST /api/query (Public Endpoint with Rate Limiting)
    Body: {"message": str, "session_id": str}
    Protected by sliding-window rate limiter per session_id.
    """
    if not request.message.strip():
        raise HTTPException(status_code=422, detail="Query message cannot be empty.")

    # 1. Enforce rate limiting per session_id
    check_rate_limit(request.session_id)

    # 2. Call async support assistant pipeline
    ticket_dc = await assistant.handle_query_async(
        query=request.message,
        session_id=request.session_id
    )

    # 3. Persist to database
    db_ticket = Ticket(
        ticket_id=ticket_dc.ticket_id,
        session_id=ticket_dc.session_id,
        created_at=ticket_dc.created_at,
        updated_at=ticket_dc.updated_at or ticket_dc.created_at,
        customer_query=ticket_dc.customer_query,
        primary_intent=ticket_dc.primary_intent,
        matched_intents=ticket_dc.matched_intents,
        sentiment=ticket_dc.sentiment,
        urgency=ticket_dc.urgency,
        confidence_score=ticket_dc.confidence_score,
        retrieved_doc_ids=ticket_dc.retrieved_doc_ids,
        retrieved_doc_titles=ticket_dc.retrieved_doc_titles,
        ai_suggested_response=ticket_dc.ai_suggested_response,
        escalate=ticket_dc.escalate,
        priority=ticket_dc.priority,
        escalation_reason=ticket_dc.escalation_reason,
        assigned_team=ticket_dc.assigned_team,
        status=ticket_dc.status,
        agent_notes=ticket_dc.agent_notes,
        assigned_agent=ticket_dc.assigned_agent
    )

    try:
        db.add(db_ticket)
        db.commit()
        db.refresh(db_ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to persist ticket to database: {str(e)}")

    ticket_schema = SupportTicketSchema.model_validate(db_ticket)

    return QueryResponse(
        ticket=ticket_schema,
        ai_response=ticket_dc.ai_suggested_response
    )
