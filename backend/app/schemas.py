"""
Pydantic Schemas for Request/Response Validation.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Customer message / question")
    session_id: Optional[str] = Field(None, description="Optional customer session identifier")

class TicketResponse(BaseModel):
    ticket_id: str
    session_id: str
    created_at: str
    updated_at: str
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
    escalation_reason: Optional[str] = None
    assigned_team: str
    status: str
    agent_notes: Optional[str] = None
    assigned_agent: Optional[str] = None

    class Config:
        from_attributes = True

class QueryResponse(BaseModel):
    ticket: TicketResponse
    response_text: str
    escalate: bool
    session_id: str
    is_safe_notice: bool = False
    notice_text: Optional[str] = None

class TicketListResponse(BaseModel):
    total: int
    tickets: List[TicketResponse]
    limit: int
    offset: int

class TicketUpdateSchema(BaseModel):
    status: Optional[str] = Field(None, description="Updated status: open, in_progress, escalated, resolved, resolved_by_ai")
    agent_notes: Optional[str] = Field(None, description="Agent notes content")
    assigned_agent: Optional[str] = Field(None, description="Assigned agent name or ID")
    priority: Optional[str] = Field(None, description="Priority level: low, medium, high, critical")
    assigned_team: Optional[str] = Field(None, description="Assigned team")

class AgentNoteCreate(BaseModel):
    note: str = Field(..., min_length=1, description="Note content to append")
    agent_name: Optional[str] = Field("Support Agent", description="Agent author name")

class AnalyticsSummary(BaseModel):
    total_tickets: int
    escalated_unresolved: int
    resolved_count: int
    critical_count: int
    priority_counts: Dict[str, int]
    status_counts: Dict[str, int]
    intent_counts: Dict[str, int]
    team_counts: Dict[str, int]

class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]
