from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.rate_limit import rate_limiter
from app.core.security import create_access_token, verify_password
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut
from app.services.auth_service import register_tenant_owner
from app.services.audit_service import log_event

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user, tenant = register_tenant_owner(payload, db)
    log_event(db, "user.register", actor_user_id=user.id, tenant_id=tenant.id, resource_type="user", resource_id=str(user.id))
    return TokenResponse(
        access_token=create_access_token(str(user.id), {"tenant_id": str(tenant.id)}),
        token_type="bearer",
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    rate_limiter.check(f"login:{payload.email}", limit=5, window_seconds=60)
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="user inactive")
    tenant_id = str(user.tenant_id) if user.tenant_id else None
    log_event(db, "user.login", actor_user_id=user.id, tenant_id=user.tenant_id)
    return TokenResponse(
        access_token=create_access_token(str(user.id), {"tenant_id": tenant_id}),
        token_type="bearer",
    )


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return UserOut(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        preferred_language=current_user.preferred_language,
        tenant_id=str(current_user.tenant_id) if current_user.tenant_id else None,
        is_platform_admin=current_user.is_platform_admin,
    )
