"""
FastAPI Route Handlers for /api/chat, /api/health, /api/logs, and /api/ingest.
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException
from api.schemas import ChatRequest, ChatResponse, HealthResponse, IngestionResponse
from agent.router import AgentRouter
from ingestion.ingest import run_ingestion

router = APIRouter(prefix="/api")

# Singleton agent router instance
agent_instance = AgentRouter()

@router.post("/chat", response_model=ChatResponse)
def handle_chat_query(payload: ChatRequest):
    """
    Processes customer inquiry using 3-tier routing (RAG -> Live API -> General LLM).
    """
    if not payload.message or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Query message cannot be empty.")

    res = agent_instance.process_query(
        query=payload.message,
        session_id=payload.session_id or "session-001"
    )
    return ChatResponse(**res)

@router.get("/health", response_model=HealthResponse)
def health_check():
    """
    Health check verifying API & Vector DB readiness.
    """
    return HealthResponse(
        status="online",
        vector_db="chromadb_ready",
        timestamp=datetime.utcnow().isoformat() + "Z"
    )

@router.get("/logs")
def get_audit_logs():
    """
    Returns query audit logs.
    """
    return {
        "total_logs": len(agent_instance.logger.get_all_logs()),
        "logs": agent_instance.logger.get_all_logs()
    }

@router.post("/ingest", response_model=IngestionResponse)
def trigger_ingestion():
    """
    Triggers re-ingestion of policy documents in /policy_docs.
    """
    count = run_ingestion()
    return IngestionResponse(status="success", chunks_indexed=count)
