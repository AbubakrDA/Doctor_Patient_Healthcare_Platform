# Database Schema (Approach)

Entity inventory (from spec). All tenant-scoped tables include `tenant_id`, `created_at`, `updated_at`, `created_by`, `updated_by` where applicable. Soft delete where clinically/financially relevant.

## Core
- Tenant, Clinic, Branch, User, Role, Permission, StaffMembership, Subscription
- Patient, GuardianRelationship, ConsentRecord, EmergencyContact, PatientIdentifier, PatientTag

## Clinical
- Consultation, ClinicalNote, Diagnosis, Medication, Prescription, TreatmentPlan
- Document, DocumentVersion, DocumentReview, OCRExtraction, ScanSession

## Scheduling
- Service, AppointmentType, AvailabilityRule, ScheduleBlock, SlotHold, Appointment, QueueEntry, FollowUp

## Communication
- Notification, NotificationTemplate, DeliveryAttempt, MessageThread, Message

## Billing/Finance
- Invoice, InvoiceLine, PaymentIntent, PaymentTransaction, Refund, Settlement, Expense, CompensationRule

## Online
- VideoMeeting, MeetingParticipant, MeetingSummary

## Governance
- AuditEvent, SecurityIncident, AgentRun, AgentToolCall, ApprovalRequest, AIModelConfig

## Constraints
- Unique slot booking: exclusion/unique constraint on (doctor_id, start_at) for non-cancelled appointments; transactional holds with expiry.
- Idempotency keys on payment creation and webhook processing.
- Tenant isolation: composite FKs and repository filters.
- Indexes on tenant_id, patient_id, doctor_id, appointment start times, status.

## Migrations
Alembic with autogenerate + manual review; one migration per phase; backward-compatible changes preferred.
