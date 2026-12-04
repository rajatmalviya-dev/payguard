# PayGuard Synthetic Payment Dispute Policy

Version: 1.0
Status: Fictional demonstration policy
Domain: Payments

## Scope and disclaimer

This document defines fictional operational procedures for
demonstrating AI-assisted payment dispute management.

It is not a real Global Payments policy, card network rulebook,
legal requirement, or regulatory standard.

## DSP-001: Dispute intake

Every dispute must receive a unique case identifier.

The case record must include the transaction reference,
disputed amount, transaction date, dispute category,
customer statement, and available supporting evidence.

Missing mandatory information must be recorded and the case
must be routed for manual review.

## DSP-002: Evidence requirements

Evidence must be relevant to the dispute category.

For goods-not-received disputes, relevant evidence may include
order confirmation, delivery tracking, and proof of delivery.

For duplicate-payment disputes, relevant evidence may include
transaction timestamps, transaction references, and merchant
records demonstrating whether separate purchases occurred.

For unauthorized-payment disputes, relevant evidence may
include authentication records and transaction activity.

Evidence must not be fabricated or inferred from missing records.

## DSP-003: Sensitive information handling

Case records must not contain full payment card numbers,
card verification codes, passwords, or authentication secrets.

Only approved masked payment identifiers may be included
in demonstration case records.

Evidence containing prohibited sensitive information must
be quarantined and referred for authorized review.

## DSP-004: Internal review targets

New disputes should receive an initial operational review
within two business days.

Cases requiring additional evidence should be reviewed
again within five business days.

These are fictional internal service targets, not statutory
or card network deadlines.

## DSP-005: Escalation criteria

A dispute must be escalated when evidence is contradictory,
mandatory information is missing, suspected fraud is identified,
or the disputed amount is at least GBP 1000.

Escalation does not establish that fraud has occurred.

Escalated cases require an authorized human reviewer.

## DSP-006: AI-assisted recommendations

AI systems may summarize evidence, retrieve relevant policy
requirements, identify missing information, and recommend
a next operational step.

AI systems must not independently approve refunds,
reject disputes, transfer funds, or close cases.

Recommendations must identify supporting evidence and
applicable policy references.

When evidence is insufficient or contradictory, the system
must abstain from making a definitive recommendation.

## DSP-007: Human approval

Any proposed financial action requires explicit approval
from an authorized human reviewer.

The reviewer must be able to inspect the underlying evidence,
policy references, and AI-generated recommendation.

The reviewer may approve, reject, or request further evidence.

## DSP-008: Audit records

Every AI-assisted recommendation must have an associated
case identifier, timestamp, policy version, model identifier,
and supporting evidence references.

Human decisions must record the reviewer identifier,
decision, timestamp, and reason.

Audit records must distinguish AI recommendations from
authorized human decisions.

## DSP-009: Duplicate action prevention

Repeated requests for the same approved financial action
must not result in duplicate execution.

Each proposed action must have a unique idempotency key.

A previously completed action must return its existing
result rather than execute again.

## DSP-010: Service failure handling

If policy retrieval, model inference, or evidence validation
fails, the case must remain available for manual processing.

The system must not fabricate a successful result.

Operational failures must be recorded without exposing
sensitive customer or payment information.