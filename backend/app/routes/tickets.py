"""
Ticket Management Endpoints for Agents and Admins.
"""
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, asc
from app.database import get_db
from app.models import Ticket
from app.schemas import TicketResponse, TicketListResponse, TicketUpdateSchema, AgentNoteCreate

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

@router.get("", response_model=TicketListResponse)
def list_tickets(
    status: Optional[str] = Query(None, description="Filter by status (open/escalated/resolved_by_ai/in_progress/resolved)"),
    priority: Optional[str] = Query(None, description="Filter by priority (low/medium/high/critical)"),
    assigned_team: Optional[str] = Query(None, description="Filter by assigned team"),
    search: Optional[str] = Query(None, description="Search keyword in query, ticket_id, or escalation reason"),
    sort_by: str = Query("created_at", description="Field to sort by: created_at, priority, status"),
    sort_order: str = Query("desc", description="Sort direction: asc or desc"),
    limit: int = Query(50, ge=1, le=200, description="Pagination limit"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: Session = Depends(get_db)
):
    query = db.query(Ticket)

    # Filter by status
    if status and status.lower() != "all":
        query = query.filter(Ticket.status == status.lower())

    # Filter by priority
    if priority and priority.lower() != "all":
        query = query.filter(Ticket.priority == priority.lower())

    # Filter by assigned_team
    if assigned_team and assigned_team.lower() != "all":
        query = query.filter(Ticket.assigned_team.ilike(f"%{assigned_team}%"))

    # Search keyword
    if search and search.strip():
        search_pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Ticket.customer_query.ilike(search_pattern),
                Ticket.ticket_id.ilike(search_pattern),
                Ticket.escalation_reason.ilike(search_pattern),
                Ticket.primary_intent.ilike(search_pattern)
            )
        )

    total = query.count()

    # Sorting
    sort_col = getattr(Ticket, sort_by, Ticket.created_at)
    if sort_order.lower() == "asc":
        query = query.order_by(asc(sort_col))
    else:
        query = query.order_by(desc(sort_col))

    tickets = query.offset(offset).limit(limit).all()

    return TicketListResponse(
        total=total,
        tickets=[TicketResponse.model_validate(t) for t in tickets],
        limit=limit,
        offset=offset
    )

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: str, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")
    return TicketResponse.model_validate(ticket)

@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: str,
    update_data: TicketUpdateSchema,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")

    if update_data.status is not None:
        ticket.status = update_data.status
        # If agent resolved it, update escalation flag if needed
        if update_data.status == "resolved":
            ticket.escalate = False

    if update_data.agent_notes is not None:
        ticket.agent_notes = update_data.agent_notes

    if update_data.assigned_agent is not None:
        ticket.assigned_agent = update_data.assigned_agent

    if update_data.priority is not None:
        ticket.priority = update_data.priority

    if update_data.assigned_team is not None:
        ticket.assigned_team = update_data.assigned_team

    ticket.updated_at = datetime.now(timezone.utc).isoformat()

    try:
        db.commit()
        db.refresh(ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update ticket: {str(e)}")

    return TicketResponse.model_validate(ticket)

@router.post("/{ticket_id}/notes", response_model=TicketResponse)
def append_agent_note(
    ticket_id: str,
    note_data: AgentNoteCreate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    agent_name = note_data.agent_name or "Support Agent"
    formatted_note = f"[{now_str} - {agent_name}]: {note_data.note.strip()}"

    if ticket.agent_notes and ticket.agent_notes.strip():
        ticket.agent_notes = f"{ticket.agent_notes}\n\n{formatted_note}"
    else:
        ticket.agent_notes = formatted_note

    ticket.updated_at = datetime.now(timezone.utc).isoformat()

    try:
        db.commit()
        db.refresh(ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to append note: {str(e)}")

    return TicketResponse.model_validate(ticket)

@router.delete("/{ticket_id}")
def delete_ticket(ticket_id: str, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")

    db.delete(ticket)
    db.commit()
    return {"message": f"Ticket '{ticket_id}' deleted successfully."}
