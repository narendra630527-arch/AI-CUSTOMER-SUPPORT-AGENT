"""
Analytics & Metrics Router for Dashboard (Phase 7).
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Ticket
from app.schemas import AnalyticsSummary
from app.auth import get_current_user, UserData

router = APIRouter(prefix="/api", tags=["Analytics"])

@router.get("/analytics", response_model=AnalyticsSummary)
def get_analytics_summary(
    db: Session = Depends(get_db),
    current_user: UserData = Depends(get_current_user)
):
    """
    GET /api/analytics (Protected Agent Endpoint)
    Returns executive metrics, status/priority counts, and intent distribution.
    """
    tickets = db.query(Ticket).all()

    total_tickets = len(tickets)
    escalated_unresolved = 0
    resolved_count = 0
    critical_count = 0

    priority_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    status_counts = {"open": 0, "escalated": 0, "in_progress": 0, "resolved": 0, "resolved_by_ai": 0}
    intent_counts = {}
    team_counts = {}

    for t in tickets:
        p = (t.priority or "low").lower()
        priority_counts[p] = priority_counts.get(p, 0) + 1
        if p == "critical":
            critical_count += 1

        s = (t.status or "open").lower()
        status_counts[s] = status_counts.get(s, 0) + 1
        if s == "resolved":
            resolved_count += 1

        if t.escalate and s != "resolved":
            escalated_unresolved += 1

        intent = t.primary_intent or "general_faq"
        intent_counts[intent] = intent_counts.get(intent, 0) + 1

        team = t.assigned_team or "General Customer Care"
        team_counts[team] = team_counts.get(team, 0) + 1

    return AnalyticsSummary(
        total_tickets=total_tickets,
        escalated_unresolved=escalated_unresolved,
        resolved_count=resolved_count,
        critical_count=critical_count,
        priority_counts=priority_counts,
        status_counts=status_counts,
        intent_counts=intent_counts,
        team_counts=team_counts
    )
