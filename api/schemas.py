"""
Pydantic Schemas for API Requests & Responses.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class ChatRequest(BaseModel):
    message: str = Field(..., description="Customer input message string")
    session_id: Optional[str] = Field("session-001", description="Unique session identifier for context memory")

class ChatResponse(BaseModel):
    session_id: str
    query: str
    response: str
    source_used: str = Field(..., description="Source path taken: RAG, LIVE_API, or GENERAL_LLM")
    confidence_score: float = Field(..., description="Confidence score between 0.0 and 1.0")
    escalate: bool = Field(False, description="Flag indicating if human takeover is recommended")
    escalation_reason: Optional[str] = Field("", description="Reason for human escalation if triggered")
    context_used: Optional[str] = Field("", description="Retrieved context string")

class HealthResponse(BaseModel):
    status: str
    vector_db: str
    timestamp: str

class IngestionResponse(BaseModel):
    status: str
    chunks_indexed: int
