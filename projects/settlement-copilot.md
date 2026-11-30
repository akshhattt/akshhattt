# Settlement Exception Copilot

## Overview

Settlement Exception Copilot is an independent payment-operations prototype. It helps a finance reviewer investigate differences between four sources of financial records:

1. Payment transactions
2. Settlement lines and batches
3. Bank transactions
4. Accounting ledger entries

A reviewer imports exports, validates and maps their columns, runs reconciliation, reviews exceptions and records a decision with supporting evidence.

## How it works

- **Import and validation:** maps supported tabular exports into a normalized model, retains source provenance and surfaces invalid or incomplete rows.
- **Deterministic reconciliation:** matches records using identifiers, settlement references, UTRs and other explicit evidence. Possible matches remain candidates until verified.
- **Exception classification:** identifies issues such as missing settlement records, amount mismatches, duplicate records, delayed settlements, fee or GST differences, missing bank credits and ledger discrepancies.
- **AI-assisted investigation:** provides an evidence-based explanation for a selected exception. The model does not determine amounts or override the reconciliation result.
- **Case management and audit:** supports reviewer notes, assignment, priority, resolution actions and an audit history.

## Core design decision

**Code decides; the model explains.**

Financial amounts, differences and exception classifications are determined by application logic. AI is constrained to explaining the evidence supplied for the selected case. Human reviewers retain control over operational decisions.

## Prototype boundaries

This is an independent prototype, not a product affiliated with Razorpay or another payment company. It does not connect to payment rails and cannot create refunds, transfers, payouts, settlements or ledger entries. The current prototype uses uploaded files and browser-session data; it is not a production multi-tenant financial-data platform. Use synthetic or otherwise non-sensitive data for demonstrations.

The source repository is private. This public page intentionally documents the product concept and safety boundaries without publishing proprietary implementation details.

## Related work

A separately scoped CSV normalization utility is available in [Financial Statement Normalizer](../open-source/financial-statement-normalizer/).
