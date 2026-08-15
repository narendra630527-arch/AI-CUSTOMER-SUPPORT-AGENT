"""
Pydantic Schemas for Request & Response Validation (Phase 7).
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Customer message")
    session_id: str = Field(..., min_length=1, description="Session identifier")

class SupportTicketSchema(BaseModel):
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
    escalation_reason: Optional[str] = None
    assigned_team: str
    status: str
    updated_at: Optional[str] = None
    agent_notes: Optional[str] = None
    assigned_agent: Optional[str] = None

    class Config:
        from_attributes = True

class QueryResponse(BaseModel):
    ticket: SupportTicketSchema
    ai_response: str

class TicketUpdateSchema(BaseModel):
    status: Optional[str] = Field(None, description="New ticket status (e.g. open, in_progress, escalated, resolved, resolved_by_ai)")
    agent_notes: Optional[str] = Field(None, description="Agent notes to update")
    assigned_agent: Optional[str] = Field(None, description="Assigned agent name")

class NoteAppendSchema(BaseModel):
    note: str = Field(..., min_length=1, description="Note content to append")
    agent_name: Optional[str] = Field("Support Agent", description="Name of the agent authoring the note")

class PaginatedTicketsResponse(BaseModel):
    total: int
    tickets: List[SupportTicketSchema]
    limit: int
    offset: int

class AnalyticsSummary(BaseModel):
    total_tickets: int
    escalated_unresolved: int
    resolved_count: int
    critical_count: int
    priority_counts: Dict[str, int]
    status_counts: Dict[str, int]
    intent_counts: Dict[str, int]
    team_counts: Dict[str, int]

class CustomerRegisterRequest(BaseModel):
    email: str = Field(..., description="Customer Gmail/email address")
    name: str = Field(..., description="Full Name")
    password: str = Field(..., min_length=4, description="Account password")

class CustomerLoginRequest(BaseModel):
    email: str = Field(..., description="Customer Gmail/email address")
    password: str = Field(..., description="Account password")

class LoginRequest(BaseModel):
    email: str = Field(..., description="Agent or admin email")
    password: str = Field(..., description="Account password")

class UserProfile(BaseModel):
    email: str
    name: str
    role: str
    team: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfile

class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "2.0.0"
    database: str = "connected"
