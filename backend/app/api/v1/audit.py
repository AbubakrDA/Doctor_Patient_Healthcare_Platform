import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import AuditEvent, User
from app.services.rbac import user_has_permission

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/{tenant_id}/events")
def list_audit_events(tenant_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not user_has_permission(db, current_user, tenant_id, "audit.read"):
        raise HTTPException(status_code=403, detail="permission denied")
    if current_user.tenant_id != tenant_id and not current_user.is_platform_admin:
        raise HTTPException(status_code=403, detail="tenant access denied")
    events = db.query(AuditEvent).filter(AuditEvent.tenant_id == tenant_id).order_by(AuditEvent.created_at.desc()).limit(100).all()
    return [
        {
            "id": str(e.id),
            "action": e.action,
            "resource_type": e.resource_type,
            "resource_id": e.resource_id,
            "actor_user_id": str(e.actor_user_id) if e.actor_user_id else None,
            "created_at": e.created_at.isoformat(),
        }
        for e in events
    ]
