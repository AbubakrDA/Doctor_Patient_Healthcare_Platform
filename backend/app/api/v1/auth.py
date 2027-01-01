import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.rate_limit import rate_limiter
from app.core.security import create_access_token, verify_password
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut
from app.services.auth_service import register_tenant_owner
from app.services.audit_service import log_event

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_auth_cookies(response: Response, access_token: str) -> None:
    max_age = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    csrf_token = secrets.token_urlsafe(32)
    response.set_cookie(
        key=settings.ACCESS_COOKIE_NAME,
        value=access_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=max_age,
        path="/",
    )
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        domain=settings.COOKIE_DOMAIN,
        max_age=max_age,
        path="/",
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(
        f"register:{client_ip}",
        limit=settings.REGISTER_RATE_LIMIT,
        window_seconds=settings.REGISTER_RATE_LIMIT_WINDOW_SECONDS,
    )
    user, tenant = register_tenant_owner(payload, db)
    log_event(
        db,
        "user.register",
        actor_user_id=user.id,
        tenant_id=tenant.id,
        resource_type="user",
        resource_id=str(user.id),
        ip_address=client_ip,
    )
    token = create_access_token(str(user.id), {"tenant_id": str(tenant.id)})
    _set_auth_cookies(response, token)
    return TokenResponse(access_token=token, token_type="bearer")


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(
        f"login:{payload.email}",
        limit=settings.LOGIN_RATE_LIMIT,
        window_seconds=settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS,
    )
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash) or not user.is_active:
        log_event(db, "user.login_failed", ip_address=client_ip)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")
    tenant_id = str(user.tenant_id) if user.tenant_id else None
    log_event(db, "user.login", actor_user_id=user.id, tenant_id=user.tenant_id, ip_address=client_ip)
    token = create_access_token(str(user.id), {"tenant_id": tenant_id})
    _set_auth_cookies(response, token)
    return TokenResponse(access_token=token, token_type="bearer")


@router.post("/logout", status_code=status.HTTP_200_OK)
def logout(response: Response):
    response.delete_cookie(key=settings.ACCESS_COOKIE_NAME, path="/", domain=settings.COOKIE_DOMAIN)
    response.delete_cookie(key=settings.CSRF_COOKIE_NAME, path="/", domain=settings.COOKIE_DOMAIN)
    return {"status": "ok"}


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
