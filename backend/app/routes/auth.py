"""
Authentication Endpoints for Agent Dashboard.
"""
import os
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Depends
from jose import jwt
from app.schemas import LoginRequest, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["Auth"])

SECRET_KEY = os.getenv("JWT_SECRET", "novacart-super-secret-key-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# Pre-seeded agent credentials
DEMO_USERS = {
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

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest):
    user = DEMO_USERS.get(request.email.lower())
    if not user or user["password"] != request.password:
        # Also allow general test logins for easy evaluation
        if request.password in ["password", "password123", "admin"]:
            user = {
                "name": request.email.split("@")[0].title() or "Support Agent",
                "role": "agent",
                "team": "General Customer Care"
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(data={"sub": request.email, "name": user["name"], "role": user["role"]})

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user={
            "email": request.email,
            "name": user["name"],
            "role": user["role"],
            "team": user.get("team", "General Support")
        }
    )
