from pydantic import BaseModel, Field
import uuid


class TenantCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    slug: str | None = None
    default_language: str = "en"
    default_timezone: str = "Africa/Cairo"
    default_currency: str = "EGP"


class TenantOut(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    status: str
    default_language: str
    default_timezone: str
    default_currency: str

    model_config = {"from_attributes": True}


class ClinicCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)


class ClinicOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    name: str
    status: str

    model_config = {"from_attributes": True}


class BranchCreate(BaseModel):
    clinic_id: uuid.UUID
    name: str = Field(min_length=2, max_length=255)
    address: str | None = None


class BranchOut(BaseModel):
    id: uuid.UUID
    tenant_id: uuid.UUID
    clinic_id: uuid.UUID
    name: str
    address: str | None
    status: str

    model_config = {"from_attributes": True}
