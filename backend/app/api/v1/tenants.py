import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Tenant, Clinic, Branch, User
from app.schemas.tenant import (
    TenantOut, ClinicCreate, ClinicOut, BranchCreate, BranchOut,
)
from app.services.rbac import user_has_permission
from app.services.audit_service import log_event

router = APIRouter(prefix="/tenants", tags=["tenants"])


def _require(user: User, db: Session, tenant_id: uuid.UUID, perm: str):
    if not user_has_permission(db, user, tenant_id, perm):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="permission denied")


@router.get("/me", response_model=TenantOut)
def get_my_tenant(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.tenant_id:
        raise HTTPException(status_code=400, detail="no tenant context")
    tenant = db.query(Tenant).filter(Tenant.id == current_user.tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="tenant not found")
    return tenant


@router.get("/{tenant_id}/clinics", response_model=list[ClinicOut])
def list_clinics(tenant_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require(current_user, db, tenant_id, "clinic.manage")
    # tenant isolation: ensure requested tenant matches user's accessible tenants
    if current_user.tenant_id != tenant_id and not current_user.is_platform_admin:
        raise HTTPException(status_code=403, detail="tenant access denied")
    return db.query(Clinic).filter(Clinic.tenant_id == tenant_id).all()


@router.post("/{tenant_id}/clinics", response_model=ClinicOut, status_code=201)
def create_clinic(tenant_id: uuid.UUID, payload: ClinicCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require(current_user, db, tenant_id, "clinic.manage")
    if current_user.tenant_id != tenant_id and not current_user.is_platform_admin:
        raise HTTPException(status_code=403, detail="tenant access denied")
    clinic = Clinic(tenant_id=tenant_id, name=payload.name)
    db.add(clinic)
    db.commit()
    db.refresh(clinic)
    log_event(db, "clinic.create", actor_user_id=current_user.id, tenant_id=tenant_id, resource_type="clinic", resource_id=str(clinic.id))
    return clinic


@router.get("/{tenant_id}/branches", response_model=list[BranchOut])
def list_branches(tenant_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require(current_user, db, tenant_id, "branch.manage")
    if current_user.tenant_id != tenant_id and not current_user.is_platform_admin:
        raise HTTPException(status_code=403, detail="tenant access denied")
    return db.query(Branch).filter(Branch.tenant_id == tenant_id).all()


@router.post("/{tenant_id}/branches", response_model=BranchOut, status_code=201)
def create_branch(tenant_id: uuid.UUID, payload: BranchCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _require(current_user, db, tenant_id, "branch.manage")
    if current_user.tenant_id != tenant_id and not current_user.is_platform_admin:
        raise HTTPException(status_code=403, detail="tenant access denied")
    # ensure clinic belongs to tenant
    clinic = db.query(Clinic).filter(Clinic.id == payload.clinic_id, Clinic.tenant_id == tenant_id).first()
    if not clinic:
        raise HTTPException(status_code=400, detail="clinic not found in tenant")
    branch = Branch(tenant_id=tenant_id, clinic_id=payload.clinic_id, name=payload.name, address=payload.address)
    db.add(branch)
    db.commit()
    db.refresh(branch)
    log_event(db, "branch.create", actor_user_id=current_user.id, tenant_id=tenant_id, resource_type="branch", resource_id=str(branch.id))
    return branch
