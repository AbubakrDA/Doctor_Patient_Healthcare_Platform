import re
import uuid
import json

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password
from app.models import Tenant, Clinic, Branch, User, Role, Permission, RolePermission, StaffMembership
from app.schemas.auth import RegisterRequest


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "tenant"


def ensure_permissions(db: Session) -> None:
    codes = [
        ("tenant.read", "Read tenant info"),
        ("tenant.manage", "Manage tenant settings"),
        ("user.manage", "Manage users"),
        ("clinic.manage", "Manage clinics"),
        ("branch.manage", "Manage branches"),
        ("patient.read", "Read patients"),
        ("patient.write", "Write patients"),
        ("clinical.read", "Read clinical records"),
        ("clinical.write", "Write clinical records"),
        ("clinical.finalize", "Finalize clinical records"),
        ("appointment.read", "Read appointments"),
        ("appointment.write", "Write appointments"),
        ("billing.read", "Read billing"),
        ("billing.write", "Write billing"),
        ("report.read", "Read reports"),
        ("audit.read", "Read audit logs"),
    ]
    existing = {p.code for p in db.query(Permission).all()}
    for code, desc in codes:
        if code not in existing:
            db.add(Permission(code=code, description=desc))
    db.commit()


def _create_role(db: Session, tenant_id: uuid.UUID, name: str, codes: list[str], is_system: bool = True) -> Role:
    role = Role(tenant_id=tenant_id, name=name, is_system=is_system)
    db.add(role)
    db.flush()
    perms = db.query(Permission).filter(Permission.code.in_(codes)).all()
    for p in perms:
        db.add(RolePermission(role_id=role.id, permission_id=p.id))
    return role


def seed_default_roles(db: Session, tenant_id: uuid.UUID) -> dict[str, Role]:
    ensure_permissions(db)
    admin_codes = [c for c, _ in [
        ("tenant.read", ""), ("tenant.manage", ""), ("user.manage", ""), ("clinic.manage", ""), ("branch.manage", ""),
        ("patient.read", ""), ("patient.write", ""), ("clinical.read", ""), ("clinical.write", ""), ("clinical.finalize", ""),
        ("appointment.read", ""), ("appointment.write", ""), ("billing.read", ""), ("billing.write", ""), ("report.read", ""), ("audit.read", "")
    ]]
    doctor_codes = ["patient.read", "patient.write", "clinical.read", "clinical.write", "clinical.finalize", "appointment.read", "appointment.write", "report.read"]
    receptionist_codes = ["patient.read", "patient.write", "appointment.read", "appointment.write", "billing.read", "billing.write"]
    accountant_codes = ["billing.read", "billing.write", "report.read", "audit.read"]
    roles = {
        "admin": _create_role(db, tenant_id, "Clinic Admin", admin_codes),
        "doctor": _create_role(db, tenant_id, "Doctor", doctor_codes),
        "receptionist": _create_role(db, tenant_id, "Receptionist", receptionist_codes),
        "accountant": _create_role(db, tenant_id, "Accountant", accountant_codes),
    }
    db.commit()
    return roles


def register_tenant_owner(payload: RegisterRequest, db: Session) -> tuple[User, Tenant]:
    ensure_permissions(db)
    tenant = Tenant(
        name=payload.tenant_name,
        slug=_slugify(payload.tenant_name),
        default_language=payload.preferred_language,
    )
    base = tenant.slug
    i = 1
    while db.query(Tenant).filter(Tenant.slug == tenant.slug).first():
        tenant.slug = f"{base}-{i}"
        i += 1
    db.add(tenant)
    db.flush()

    clinic = Clinic(tenant_id=tenant.id, name=f"{payload.tenant_name} Clinic")
    db.add(clinic)
    db.flush()

    branch = Branch(tenant_id=tenant.id, clinic_id=clinic.id, name="Main Branch")
    db.add(branch)
    db.flush()

    roles = seed_default_roles(db, tenant.id)

    try:
        user = User(
            tenant_id=tenant.id,
            email=payload.email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            preferred_language=payload.preferred_language,
        )
        db.add(user)
        db.flush()

        db.add(StaffMembership(
            tenant_id=tenant.id,
            user_id=user.id,
            clinic_id=clinic.id,
            branch_id=branch.id,
            role_id=roles["admin"].id,
        ))
        db.commit()
    except IntegrityError as e:
        db.rollback()
        msg = str(getattr(e, "orig", e)).lower()
        if "users_email_key" in msg or "duplicate key value violates unique constraint" in msg or "unique constraint failed: users.email" in msg:
            raise HTTPException(status_code=409, detail="Email already registered")
        raise
    except Exception as e:
        db.rollback()
        msg = str(e).lower()
        if "users_email_key" in msg or "duplicate key value violates unique constraint" in msg or "unique constraint failed: users.email" in msg:
            raise HTTPException(status_code=409, detail="Email already registered")
        raise

    db.refresh(user)
    db.refresh(tenant)
    return user, tenant
