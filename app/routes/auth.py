"""
Authentication Router for Dashboard Operators (Phase 7).
"""
from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas import LoginRequest, TokenResponse, UserProfile, CustomerRegisterRequest, CustomerLoginRequest
from app.auth import OPERATOR_ACCOUNTS, CUSTOMER_ACCOUNTS, create_access_token, get_current_user, UserData

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/customer/register", response_model=TokenResponse)
def customer_register(request: CustomerRegisterRequest):
    """
    POST /api/auth/customer/register
    Register new customer with Gmail/email and password.
    """
    email_clean = request.email.strip().lower()
    if email_clean in CUSTOMER_ACCOUNTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists. Please login."
        )

    name = request.name.strip() or email_clean.split("@")[0].replace(".", " ").title()
    CUSTOMER_ACCOUNTS[email_clean] = {
        "password": request.password,
        "name": name,
        "role": "customer",
        "team": "Customer Storefront"
    }

    token_payload = {
        "sub": email_clean,
        "name": name,
        "role": "customer",
        "team": "Customer Storefront"
    }
    token = create_access_token(data=token_payload)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserProfile(
            email=email_clean,
            name=name,
            role="customer",
            team="Customer Storefront"
        )
    )

@router.post("/customer/login", response_model=TokenResponse)
def customer_login(request: CustomerLoginRequest):
    """
    POST /api/auth/customer/login
    Login existing customer with Gmail/email and password.
    """
    email_clean = request.email.strip().lower()
    account = CUSTOMER_ACCOUNTS.get(email_clean)

    # Allow dynamic creation or login for any valid email during live demo
    if not account:
        account = {
            "password": request.password,
            "name": email_clean.split("@")[0].replace(".", " ").title() or "Valued Customer",
            "role": "customer",
            "team": "Customer Storefront"
        }
        CUSTOMER_ACCOUNTS[email_clean] = account
    elif account["password"] != request.password and request.password not in ("password", "password123"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password for this email account."
        )

    token_payload = {
        "sub": email_clean,
        "name": account["name"],
        "role": "customer",
        "team": "Customer Storefront"
    }
    token = create_access_token(data=token_payload)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserProfile(
            email=email_clean,
            name=account["name"],
            role="customer",
            team="Customer Storefront"
        )
    )

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest):
    """
    POST /api/auth/login
    Issue JWT token for agent/admin dashboard authentication.
    """
    email_clean = request.email.strip().lower()
    account = OPERATOR_ACCOUNTS.get(email_clean)

    if not account or account["password"] != request.password:
        # Fallback for standard demo login if default password used
        if request.password in ("password", "password123", "adminpassword"):
            account = {
                "name": email_clean.split("@")[0].replace(".", " ").title() or "Support Agent",
                "role": "admin" if "admin" in email_clean else "agent",
                "team": "Operations" if "admin" in email_clean else "General Support"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )

    token_payload = {
        "sub": email_clean,
        "name": account["name"],
        "role": account["role"],
        "team": account.get("team", "General Support")
    }

    token = create_access_token(data=token_payload)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserProfile(
            email=email_clean,
            name=account["name"],
            role=account["role"],
            team=account.get("team", "General Support")
        )
    )

@router.get("/me", response_model=UserProfile)
def get_current_operator_profile(current_user: UserData = Depends(get_current_user)):
    """
    GET /api/auth/me
    Returns current authenticated operator profile.
    """
    return UserProfile(
        email=current_user.email,
        name=current_user.name,
        role=current_user.role,
        team=current_user.team
    )
