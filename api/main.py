"""
Main FastAPI Application Entrypoint.
"""
import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from api.routes import router as api_router

app = FastAPI(
    title="AI Customer Support Agent API",
    description="Multi-Source Grounded Support Agent with RAG Policy Docs, Live APIs & Escalation Engine",
    version="1.0.0"
)

# Enable CORS for frontend widget testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Attach API routes
app.include_router(api_router)

# Mount frontend directory if available
frontend_dir = os.path.join(root_dir, "frontend")
if os.path.exists(frontend_dir):
    app.mount("/frontend", StaticFiles(directory=frontend_dir, html=True), name="frontend")

@app.get("/")
def read_root():
    return {
        "message": "AI Customer Support Agent API is running.",
        "docs": "/docs",
        "chat_endpoint": "/api/chat",
        "frontend_widget": "/frontend/index.html"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host="127.0.0.1", port=8000, reload=True)
