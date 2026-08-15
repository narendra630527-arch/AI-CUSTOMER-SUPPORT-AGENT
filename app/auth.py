"""
JWT Authentication & Authorization Utilities for NovaCart Support (Phase 7).
Protects agent and admin dashboard endpoints while leaving customer query endpoint public.
"""
import os
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pydantic import BaseModel

SECRET_KEY = os.getenv("JWT_SECRET", "novacart-super-secret-key-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

security = HTTPBearer(auto_error=False)

class UserData(BaseModel):
    email: str
    name: str
    role: str = "agent"  # "agent" or "admin"
    team: str = "General Customer Care"

# Customer accounts in-memory store
CUSTOMER_ACCOUNTS: Dict[str, Dict[str, Any]] = {
    "user@gmail.com": {
        "password": "password123",
        "name": "NovaCart User",
        "role": "customer",
        "team": "Customer Storefront"
    }
}

# Default operator accounts
OPERATOR_ACCOUNTS: Dict[str, Dict[str, Any]] = {
    "agent@novacart.com": {
        "password": "password123",
        "name": "Sarah Jenkins",
        "role": "agent",
        "team": "Tier-2 Technical Support"
    },
    "admin@novacart.com": {
        "password": "adminpassword",
        "name": "Alex Rivera",
        "role": "admin",
        "team": "Operations"
    }
}

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create signed JWT access token."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate JWT access token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> UserData:
    """
    FastAPI Dependency: enforces valid JWT bearer token for protected agent endpoints.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return UserData(
        email=payload.get("sub", ""),
        name=payload.get("name", "Support Agent"),
        role=payload.get("role", "agent"),
        team=payload.get("team", "General Support")
    )
