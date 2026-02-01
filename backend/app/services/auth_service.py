"""
Authentication Service
"""

from typing import Optional
from datetime import timedelta
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    create_access_token, create_refresh_token, decode_token,
    verify_password, get_password_hash
)
from app.models.user import User, Authority
from app.services.user_service import user_service
from app.schemas.auth import Token, AuthResponse


class AuthService:
    """Service for authentication operations"""
    
    async def authenticate(
        self,
        db: AsyncSession,
        email: str,
        password: str
    ) -> Optional[AuthResponse]:
        """Authenticate user and return tokens"""
        user = await user_service.authenticate(db, email, password)
        if not user:
            return None
        
        if not user.is_active:
            return None
        
        # Create tokens
        access_token = create_access_token(
            subject=user.email,
            user_id=str(user.id),
            tenant_id=str(user.tenant_id) if user.tenant_id else None,
            customer_id=str(user.customer_id) if user.customer_id else None,
            authority=user.authority.value
        )
        
        refresh_token = create_refresh_token(str(user.id))
        
        token = Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )
        
        return AuthResponse(
            token=token,
            user_id=user.id,
            email=user.email,
            authority=user.authority.value,
            tenant_id=user.tenant_id,
            customer_id=user.customer_id,
            first_name=user.first_name,
            last_name=user.last_name
        )
    
    async def refresh_token(
        self,
        db: AsyncSession,
        refresh_token: str
    ) -> Optional[Token]:
        """Refresh access token"""
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                return None
            
            user_id = payload.get("sub")
            user = await user_service.get_by_id(db, UUID(user_id))
            
            if not user or not user.is_active:
                return None
            
            # Create new tokens
            access_token = create_access_token(
                subject=user.email,
                user_id=str(user.id),
                tenant_id=str(user.tenant_id) if user.tenant_id else None,
                customer_id=str(user.customer_id) if user.customer_id else None,
                authority=user.authority.value
            )
            
            new_refresh_token = create_refresh_token(str(user.id))
            
            return Token(
                access_token=access_token,
                refresh_token=new_refresh_token,
                token_type="bearer",
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
        except Exception:
            return None
    
    async def change_password(
        self,
        db: AsyncSession,
        user_id: UUID,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change user password"""
        return await user_service.change_password(
            db, user_id, current_password, new_password
        )
    
    async def create_sys_admin(
        self,
        db: AsyncSession,
        email: str,
        password: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> User:
        """Create system admin user"""
        from app.schemas.user import UserCreate
        
        user_in = UserCreate(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            authority=Authority.SYS_ADMIN
        )
        
        return await user_service.create_user(db, user_in)
    
    async def create_tenant_admin(
        self,
        db: AsyncSession,
        tenant_id: UUID,
        email: str,
        password: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ) -> User:
        """Create tenant admin user"""
        from app.schemas.user import UserCreate
        
        user_in = UserCreate(
            email=email,
            password=password,
            tenant_id=tenant_id,
            first_name=first_name,
            last_name=last_name,
            authority=Authority.TENANT_ADMIN
        )
        
        return await user_service.create_user(db, user_in)


# Create singleton instance
auth_service = AuthService()
