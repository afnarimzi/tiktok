"""
JWT Authentication and Role-based Access Control
Handles login, token generation, and user roles
"""
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from database import get_db
from models import User
from logger import log_auth_event

load_dotenv()

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token scheme
security = HTTPBearer()

class AuthManager:
    """Handles all authentication operations"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash password"""
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except JWTError:
            return None
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            log_auth_event("login_failed", status="user_not_found")
            return None
        
        if not user.is_active:
            log_auth_event("login_failed", user_id=user.id, status="user_inactive")
            return None
        
        if not AuthManager.verify_password(password, user.hashed_password):
            log_auth_event("login_failed", user_id=user.id, status="wrong_password")
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()
        
        log_auth_event("login_success", user_id=user.id)
        return user

# Dependency functions for FastAPI

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user from JWT token"""
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        payload = AuthManager.verify_token(token)
        
        if payload is None:
            raise credentials_exception
        
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == email).first()
    if user is None or not user.is_active:
        raise credentials_exception
    
    return user

def require_role(required_roles: list):
    """Decorator to require specific user roles"""
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {required_roles}"
            )
        return current_user
    return role_checker

# Role-based dependencies
def get_admin_user(current_user: User = Depends(require_role(["admin"]))):
    """Require admin role"""
    return current_user

def get_analyst_or_admin(current_user: User = Depends(require_role(["admin", "analyst"]))):
    """Require analyst or admin role"""
    return current_user

def get_any_authenticated_user(current_user: User = Depends(get_current_user)):
    """Any authenticated user (admin, analyst, viewer)"""
    return current_user

# Pydantic models for API
from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: Dict[str, Any]

class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime]

def create_demo_users(db: Session):
    """Create demo users for development"""
    demo_users = [
        {
            "email": "admin@demo.com",
            "password": "Demo@1234",
            "role": "admin"
        },
        {
            "email": "analyst@demo.com", 
            "password": "Demo@1234",
            "role": "analyst"
        },
        {
            "email": "viewer@demo.com",
            "password": "Demo@1234", 
            "role": "viewer"
        }
    ]
    
    for user_data in demo_users:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data["email"]).first()
        if not existing_user:
            hashed_password = AuthManager.get_password_hash(user_data["password"])
            user = User(
                email=user_data["email"],
                hashed_password=hashed_password,
                role=user_data["role"],
                is_active=True
            )
            db.add(user)
    
    db.commit()
    print("✅ Demo users created successfully")

if __name__ == "__main__":
    # Test authentication
    from database import SessionLocal, create_tables
    
    create_tables()
    db = SessionLocal()
    create_demo_users(db)
    db.close()
    
    print("Demo users:")
    print("admin@demo.com / Demo@1234 (admin)")
    print("analyst@demo.com / Demo@1234 (analyst)")  
    print("viewer@demo.com / Demo@1234 (viewer)")