"""
FastAPI Backend Application for NovaCart AI Customer Support (Phase 7 - Auth & Deployment).
"""
import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure support_assistant and app packages are discoverable
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from app.database import init_db
from app.middleware import ObservabilityMiddleware
from app.routes import health, query, tickets, analytics, auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite/Postgres database tables on startup
    init_db()
    yield

app = FastAPI(
    title="NovaCart Support Assistant API",
    description="Production-Ready AI Customer Support API with JWT Auth, Rate Limiting & Observability (Phase 7)",
    version="2.0.0",
    lifespan=lifespan
)

# Attach structured logging & latency observability middleware
app.add_middleware(ObservabilityMiddleware)

# Configure CORS with explicit localhost origins and regex for local development
allowed_origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

cors_env = os.getenv("CORS_ORIGINS")
if cors_env and cors_env.strip() != "*":
    for o in cors_env.split(","):
        if o.strip() and o.strip() not in allowed_origins:
            allowed_origins.append(o.strip())

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Phase 7 routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(query.router)
app.include_router(tickets.router)
app.include_router(analytics.router)

@app.get("/")
def root():
    return {
        "message": "NovaCart AI Customer Support API is running with Auth & Rate Limiting.",
        "phase": "Phase 7 - Auth & Production Deployment",
        "docs": "/docs",
        "health": "/api/health"
    }
