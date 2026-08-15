"""
Main FastAPI Application for NovaCart AI Customer Support Agent System.
"""
import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Add parent directory to sys.path so support_assistant package is accessible
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
root_dir = os.path.dirname(parent_dir)
for p in [root_dir, parent_dir]:
    if p not in sys.path:
        sys.path.insert(0, p)

from app.database import init_db
from app.routes import health, query, tickets, analytics, auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize DB tables
    init_db()
    yield
    # Shutdown

app = FastAPI(
    title="NovaCart AI Customer Support API",
    description="Production-grade AI Support Assistant Backend powered by grounded retrieval & multi-tier escalation.",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
cors_origins_env = os.getenv("CORS_ORIGINS", "")
if cors_origins_env:
    allowed_origins = [o.strip() for o in cors_origins_env.split(",") if o.strip()]
else:
    allowed_origins = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
        "http://127.0.0.1:3000",
        "*"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(health.router)
app.include_router(query.router)
app.include_router(tickets.router)
app.include_router(analytics.router)
app.include_router(auth.router)

@app.get("/")
def root():
    return {
        "name": "NovaCart AI Customer Support Agent API",
        "status": "online",
        "documentation": "/docs",
        "health_check": "/api/health",
        "endpoints": {
            "query": "POST /api/query",
            "tickets": "GET /api/tickets",
            "ticket_detail": "GET /api/tickets/{ticket_id}",
            "update_ticket": "PATCH /api/tickets/{ticket_id}",
            "append_note": "POST /api/tickets/{ticket_id}/notes",
            "analytics": "GET /api/analytics",
            "auth_login": "POST /api/auth/login"
        }
    }
