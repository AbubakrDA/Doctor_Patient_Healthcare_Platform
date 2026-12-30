# Payment Integration Guide

## Architecture
Central Payment Orchestration Layer with a common internal payment interface and separate adapters per provider.

## Interfaces
- `PaymentProvider.create_intent(invoice, amount, currency, idempotency_key) -> PaymentIntent`
- `verify_webhook(headers, body) -> ProviderEvent`
- `get_status(provider_reference) -> PaymentStatus`
- `refund(transaction, amount, reason) -> Refund` (human approval required)

## Providers (initial)
- Fawry Accept (evaluate/onboard)
- Paymob (evaluate/onboard)
- Cash / bank transfer (core ledger workflow)

## Lifecycle
Invoice created → Payment intent → Checkout/reference issued → Customer pays → Authenticated webhook/status verification → Transaction marked paid → Ledger entry posted once → Service confirmed → Receipt + notifications.

## Controls
- Never trust frontend redirect or LLM statements as proof.
- Idempotency for creation, webhook processing, ledger posting.
- Store provider transaction IDs and event history.
- No PAN/CVV storage.
- Refunds/adjustments require permission + human approval.
- Reconcile provider settlement reports.
