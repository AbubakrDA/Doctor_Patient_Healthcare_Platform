from datetime import date, datetime
import uuid

from pydantic import BaseModel, EmailStr, Field


class PatientCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=128)
    last_name: str = Field(min_length=1, max_length=128)
    full_name_ar: str | None = Field(default=None, max_length=255)
    mrn: str | None = Field(default=None, max_length=64)
    clinic_id: uuid.UUID | None = None
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, max_length=16)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    national_id: str | None = Field(default=None, max_length=64)
    address: str | None = None
    blood_type: str | None = Field(default=None, max_length=8)
    allergies: str | None = None
    notes: str | None = None


class PatientUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=128)
    last_name: str | None = Field(default=None, min_length=1, max_length=128)
    full_name_ar: str | None = Field(default=None, max_length=255)
    clinic_id: uuid.UUID | None = None
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, max_length=16)
    phone: str | None = Field(default=None, max_length=32)
    email: EmailStr | None = None
    national_id: str | None = Field(default=None, max_length=64)
    address: str | None = None
    blood_type: str | None = Field(default=None, max_length=8)
    allergies: str | None = None
    notes: str | None = None
    is_active: bool | None = None


class PatientOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    clinic_id: uuid.UUID | None
    mrn: str
    first_name: str
    last_name: str
    full_name_ar: str | None
    date_of_birth: date | None
    gender: str | None
    phone: str | None
    email: str | None
    national_id: str | None
    address: str | None
    blood_type: str | None
    allergies: str | None
    notes: str | None
    is_active: bool

    model_config = {"from_attributes": True}


class EmergencyContactCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    relationship_type: str = Field(min_length=1, max_length=64)
    phone: str = Field(min_length=3, max_length=32)
    is_primary: bool = False


class EmergencyContactOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    patient_id: uuid.UUID
    name: str
    relationship_type: str
    phone: str
    is_primary: bool

    model_config = {"from_attributes": True}


class ConsentRecordCreate(BaseModel):
    consent_type: str = Field(min_length=1, max_length=64)
    granted: bool = True
    notes: str | None = None


class ConsentRecordOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    patient_id: uuid.UUID
    consent_type: str
    granted: bool
    granted_at: datetime
    revoked_at: datetime | None
    notes: str | None

    model_config = {"from_attributes": True}
