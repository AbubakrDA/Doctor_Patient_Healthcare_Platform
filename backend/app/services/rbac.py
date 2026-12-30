import uuid

from sqlalchemy.orm import Session

from app.models import User, StaffMembership, RolePermission, Permission, Role


def user_has_permission(db: Session, user: User, tenant_id: uuid.UUID, permission_code: str) -> bool:
    if user.is_platform_admin:
        return permission_code.startswith("platform.")
    if user.tenant_id is not None and user.tenant_id == tenant_id:
        # direct tenant owner/admin without membership still allowed for tenant.manage? require membership
        pass
    memberships = db.query(StaffMembership).filter(
        StaffMembership.user_id == user.id,
        StaffMembership.tenant_id == tenant_id,
        StaffMembership.is_active.is_(True),
    ).all()
    if not memberships:
        return False
    role_ids = [m.role_id for m in memberships]
    count = (
        db.query(RolePermission)
        .join(Permission, Permission.id == RolePermission.permission_id)
        .filter(RolePermission.role_id.in_(role_ids), Permission.code == permission_code)
        .count()
    )
    return count > 0


def get_user_tenants(db: Session, user: User) -> list[uuid.UUID]:
    if user.is_platform_admin:
        return []
    ids = {user.tenant_id} if user.tenant_id else set()
    for m in db.query(StaffMembership).filter(StaffMembership.user_id == user.id, StaffMembership.is_active.is_(True)).all():
        ids.add(m.tenant_id)
    return list(ids)
