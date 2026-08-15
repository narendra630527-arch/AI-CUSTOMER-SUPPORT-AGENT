"""
Protected Ticket Management Endpoints for Agents and Admins (Phase 7).
Requires valid JWT authentication header for all ticket operations.
"""
from typing import Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Ticket
from app.schemas import SupportTicketSchema, TicketUpdateSchema, NoteAppendSchema, PaginatedTicketsResponse
from app.auth import get_current_user, UserData

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

@router.get("", response_model=PaginatedTicketsResponse)
def list_tickets(
    status: Optional[str] = Query(None, description="Filter by status: open, escalated, resolved_by_ai, in_progress, resolved"),
    priority: Optional[str] = Query(None, description="Filter by priority: low, medium, high, critical"),
    assigned_team: Optional[str] = Query(None, description="Filter by assigned team"),
    search: Optional[str] = Query(None, description="Search keyword in query or ticket ID"),
    limit: int = Query(50, ge=1, le=200, description="Pagination limit"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: Session = Depends(get_db),
    current_user: UserData = Depends(get_current_user)
):
    """
    GET /api/tickets (Protected Agent Endpoint)
    List all tickets with pagination and filtering by status, priority, and assigned_team.
    """
    query = db.query(Ticket)

    if status and status.lower() != "all":
        query = query.filter(Ticket.status == status.lower())

    if priority and priority.lower() != "all":
        query = query.filter(Ticket.priority == priority.lower())

    if assigned_team and assigned_team.lower() != "all":
        query = query.filter(Ticket.assigned_team.ilike(f"%{assigned_team}%"))

    if search and search.strip():
        search_pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Ticket.customer_query.ilike(search_pattern),
                Ticket.ticket_id.ilike(search_pattern),
                Ticket.primary_intent.ilike(search_pattern)
            )
        )

    total = query.count()
    tickets = query.order_by(Ticket.created_at.desc()).offset(offset).limit(limit).all()

    return PaginatedTicketsResponse(
        total=total,
        tickets=[SupportTicketSchema.model_validate(t) for t in tickets],
        limit=limit,
        offset=offset
    )

@router.get("/{ticket_id}", response_model=SupportTicketSchema)
def get_ticket(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: UserData = Depends(get_current_user)
):
    """
    GET /api/tickets/{ticket_id} (Protected Agent Endpoint)
    Fetch a single ticket by ticket_id. Raises 404 if not found.
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")
    return SupportTicketSchema.model_validate(ticket)

@router.patch("/{ticket_id}", response_model=SupportTicketSchema)
def update_ticket(
    ticket_id: str,
    update: TicketUpdateSchema,
    db: Session = Depends(get_db),
    current_user: UserData = Depends(get_current_user)
):
    """
    PATCH /api/tickets/{ticket_id} (Protected Agent Endpoint)
    Update status and update agent notes.
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")

    if update.status is not None:
        ticket.status = update.status
        if update.status.lower() == "resolved":
            ticket.escalate = False

    if update.agent_notes is not None:
        ticket.agent_notes = update.agent_notes

    if update.assigned_agent is not None:
        ticket.assigned_agent = update.assigned_agent
    elif not ticket.assigned_agent:
        ticket.assigned_agent = current_user.name

    ticket.updated_at = datetime.now(timezone.utc).isoformat()

    try:
        db.commit()
        db.refresh(ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update ticket: {str(e)}")

    return SupportTicketSchema.model_validate(ticket)

@router.post("/{ticket_id}/notes", response_model=SupportTicketSchema)
def append_ticket_note(
    ticket_id: str,
    note_data: NoteAppendSchema,
    db: Session = Depends(get_db),
    current_user: UserData = Depends(get_current_user)
):
    """
    POST /api/tickets/{ticket_id}/notes (Protected Agent Endpoint)
    Append timestamped agent notes without overwriting the record.
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket with ID '{ticket_id}' not found.")

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    agent_name = note_data.agent_name or current_user.name
    formatted_note = f"[{now_str} - {agent_name}]: {note_data.note.strip()}"

    if ticket.agent_notes and ticket.agent_notes.strip():
        ticket.agent_notes = f"{ticket.agent_notes}\n{formatted_note}"
    else:
        ticket.agent_notes = formatted_note

    ticket.updated_at = datetime.now(timezone.utc).isoformat()

    try:
        db.commit()
        db.refresh(ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to append note: {str(e)}")

    return SupportTicketSchema.model_validate(ticket)
