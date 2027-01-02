import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Clinic, ConsentRecord, EmergencyContact, Patient, User
from app.schemas.patient import (
    ConsentRecordCreate,
    ConsentRecordOut,
    EmergencyContactCreate,
    EmergencyContactOut,
    PatientCreate,
    PatientOut,
    PatientUpdate,
)
from app.services.audit_service import log_event
from app.services.rbac import user_has_permission

router = APIRouter(prefix="/patients", tags=["patients"])


def _require_tenant_perm(user: User, db: Session, perm: str) -> uuid.UUID:
    if not user.tenant_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="no tenant context")
    if not user_has_permission(db, user, user.tenant_id, perm):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="permission denied")
    return user.tenant_id


def _get_patient_or_404(db: Session, tenant_id: uuid.UUID, patient_id: uuid.UUID) -> Patient:
    patient = db.query(Patient).filter(Patient.id == patient_id, Patient.tenant_id == tenant_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="patient not found")
    return patient


@router.get("", response_model=list[PatientOut])
def list_patients(
    q: str | None = Query(default=None, max_length=128),
    include_inactive: bool = False,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.read")
    query = db.query(Patient).filter(Patient.tenant_id == tenant_id)
    if not include_inactive:
        query = query.filter(Patient.is_active.is_(True))
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Patient.first_name.ilike(term),
                Patient.last_name.ilike(term),
                Patient.full_name_ar.ilike(term),
                Patient.mrn.ilike(term),
                Patient.phone.ilike(term),
            )
        )
    return query.order_by(Patient.created_at.desc()).offset(offset).limit(limit).all()


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.write")
    if payload.clinic_id:
        clinic = db.query(Clinic).filter(Clinic.id == payload.clinic_id, Clinic.tenant_id == tenant_id).first()
        if not clinic:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="clinic not found in tenant")

    mrn = (payload.mrn or f"MRN-{uuid.uuid4().hex[:8].upper()}").strip()
    patient = Patient(
        tenant_id=tenant_id,
        clinic_id=payload.clinic_id,
        mrn=mrn,
        first_name=payload.first_name,
        last_name=payload.last_name,
        full_name_ar=payload.full_name_ar,
        date_of_birth=payload.date_of_birth,
        gender=payload.gender,
        phone=payload.phone,
        email=payload.email,
        national_id=payload.national_id,
        address=payload.address,
        blood_type=payload.blood_type,
        allergies=payload.allergies,
        notes=payload.notes,
    )
    db.add(patient)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="MRN already exists in tenant")
    db.refresh(patient)
    client_ip = request.client.host if request.client else None
    log_event(
        db,
        "patient.create",
        actor_user_id=current_user.id,
        tenant_id=tenant_id,
        resource_type="patient",
        resource_id=str(patient.id),
        ip_address=client_ip,
    )
    return patient


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(
    patient_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.read")
    return _get_patient_or_404(db, tenant_id, patient_id)


@router.patch("/{patient_id}", response_model=PatientOut)
def update_patient(
    patient_id: uuid.UUID,
    payload: PatientUpdate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.write")
    patient = _get_patient_or_404(db, tenant_id, patient_id)
    updates = payload.model_dump(exclude_unset=True)
    if "clinic_id" in updates and updates["clinic_id"] is not None:
        clinic = db.query(Clinic).filter(Clinic.id == updates["clinic_id"], Clinic.tenant_id == tenant_id).first()
        if not clinic:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="clinic not found in tenant")
    for key, value in updates.items():
        setattr(patient, key, value)
    db.commit()
    db.refresh(patient)
    client_ip = request.client.host if request.client else None
    log_event(
        db,
        "patient.update",
        actor_user_id=current_user.id,
        tenant_id=tenant_id,
        resource_type="patient",
        resource_id=str(patient.id),
        ip_address=client_ip,
    )
    return patient


@router.delete("/{patient_id}", response_model=PatientOut)
def deactivate_patient(
    patient_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.write")
    patient = _get_patient_or_404(db, tenant_id, patient_id)
    patient.is_active = False
    db.commit()
    db.refresh(patient)
    client_ip = request.client.host if request.client else None
    log_event(
        db,
        "patient.deactivate",
        actor_user_id=current_user.id,
        tenant_id=tenant_id,
        resource_type="patient",
        resource_id=str(patient.id),
        ip_address=client_ip,
    )
    return patient


@router.get("/{patient_id}/emergency-contacts", response_model=list[EmergencyContactOut])
def list_emergency_contacts(
    patient_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.read")
    _get_patient_or_404(db, tenant_id, patient_id)
    return (
        db.query(EmergencyContact)
        .filter(EmergencyContact.tenant_id == tenant_id, EmergencyContact.patient_id == patient_id)
        .all()
    )


@router.post("/{patient_id}/emergency-contacts", response_model=EmergencyContactOut, status_code=status.HTTP_201_CREATED)
def add_emergency_contact(
    patient_id: uuid.UUID,
    payload: EmergencyContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.write")
    _get_patient_or_404(db, tenant_id, patient_id)
    contact = EmergencyContact(
        tenant_id=tenant_id,
        patient_id=patient_id,
        name=payload.name,
        relationship_type=payload.relationship_type,
        phone=payload.phone,
        is_primary=payload.is_primary,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.get("/{patient_id}/consents", response_model=list[ConsentRecordOut])
def list_consents(
    patient_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.read")
    _get_patient_or_404(db, tenant_id, patient_id)
    return (
        db.query(ConsentRecord)
        .filter(ConsentRecord.tenant_id == tenant_id, ConsentRecord.patient_id == patient_id)
        .order_by(ConsentRecord.granted_at.desc())
        .all()
    )


@router.post("/{patient_id}/consents", response_model=ConsentRecordOut, status_code=status.HTTP_201_CREATED)
def record_consent(
    patient_id: uuid.UUID,
    payload: ConsentRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tenant_id = _require_tenant_perm(current_user, db, "patient.write")
    _get_patient_or_404(db, tenant_id, patient_id)
    consent = ConsentRecord(
        tenant_id=tenant_id,
        patient_id=patient_id,
        consent_type=payload.consent_type,
        granted=payload.granted,
        notes=payload.notes,
    )
    db.add(consent)
    db.commit()
    db.refresh(consent)
    return consent
