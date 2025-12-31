"""
Authentication API endpoints
Simple email/password with JWT tokens
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from typing import Optional
import logging

from auth.simple_auth import hash_password, verify_password, create_access_token, verify_token
from models.user import User
from db_config import get_db

router = APIRouter(prefix="/api/auth", tags=["authentication"])
security = HTTPBearer()
logger = logging.getLogger(__name__)

class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone_number: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    email: str
    total_spent: float
    usage_limit: float
    remaining: float
    created_at: str

@router.post("/signup")
async def signup(request: SignupRequest, db: Session = Depends(get_db)):
    """
    Register a new user
    Returns user info without token (must login after signup)
    """
    from services.activity_tracker import ActivityTracker
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user = User(
        email=request.email,
        hashed_password=hash_password(request.password),
        full_name=request.full_name,
        phone_number=request.phone_number,
        total_spent=0.0,
        usage_limit=5.0  # $5 default
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Log activity
    tracker = ActivityTracker(db)
    tracker.log_activity(
        user_id=user.id,
        action_type='signup',
        extra_data={'email': user.email}
    )
    
    logger.info(f"New user registered: {user.email}")
    
    return {
        "message": "User created successfully",
        "email": user.email,
        "usage_limit": user.usage_limit
    }


@router.post("/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login and receive JWT token
    """
    from services.activity_tracker import ActivityTracker
    
    # Find user
    user = db.query(User).filter(User.email == request.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Log activity
    tracker = ActivityTracker(db)
    tracker.log_activity(
        user_id=user.id,
        action_type='login',
        extra_data={'email': user.email}
    )
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    logger.info(f"User logged in: {user.email}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "email": user.email,
            "full_name": user.full_name,
            "phone_number": user.phone_number,
            "total_spent": user.total_spent,
            "usage_limit": user.usage_limit,
            "remaining": user.usage_limit - user.total_spent,
            "created_at": user.created_at.isoformat()
        }
    }

@router.get("/me")
async def get_current_user_info(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Get current user information from token
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    email = verify_token(token)
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "email": user.email,
        "total_spent": user.total_spent,
        "usage_limit": user.usage_limit,
        "remaining": user.usage_limit - user.total_spent,
        "created_at": user.created_at.isoformat(),
        "guide_count": 0  # TODO: Count from guides table
    }

# Dependency for protected routes
async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user
    Use in protected endpoints
    
    In DEV_MODE, returns a mock user without authentication
    """
    from config import settings
    
    # DEV MODE: Skip authentication for local testing
    if settings.dev_mode:
        logger.info("⚠️  DEV_MODE: Skipping authentication, using mock user")
        
        # Return or create a dev user
        dev_user = db.query(User).filter(User.email == "dev@test.local").first()
        if not dev_user:
            dev_user = User(
                email="dev@test.local",
                hashed_password=hash_password("dev123"),
                total_spent=0.0,
                usage_limit=999.0,  # High limit for testing
                is_active=True
            )
            db.add(dev_user)
            db.commit()
            db.refresh(dev_user)
        
        return dev_user
    
    # PRODUCTION MODE: Require authentication
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    token = authorization.replace("Bearer ", "")
    email = verify_token(token)
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user = db.query(User).filter(User.email == email).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user

@router.get("/analytics")
async def get_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get platform analytics (admin only for now)
    """
    from services.activity_tracker import ActivityTracker
    
    tracker = ActivityTracker(db)
    
    # Get analytics summary
    summary = tracker.get_analytics_summary(days=30)
    
    # Add user-specific stats
    user_activity = tracker.get_user_activity(current_user.id, limit=10)
    
    return {
        "user_activity": [
            {
                "action": a.action_type,
                "timestamp": a.timestamp.isoformat(),
                "metadata": a.metadata
            }
            for a in user_activity
        ],
        "platform_stats": summary
    }
