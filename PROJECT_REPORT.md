# BudgetPilot project report

## Problem and objective

A student's available cash can overstate spending capacity when bills and savings commitments are still outstanding. The project aims to make these commitments visible and reduce the effort required to maintain an expense ledger.

## Method and implementation

The repository review identified a cloud-oriented Next.js product and an earlier Python SQLite implementation. The local edition uses Flask for direct browser microphone integration and SQLite for reproducible classroom setup. Legacy expense import preserves existing data while isolating the new account schema.

The model translates a request into tool calls. Explicit approval separates interpretation from posting. Integer calculations, replay checks and dashboard readback let an evaluator verify each result. The demo illustrates why this matters. A student with 5,000 cash and 5,200 in remaining commitments faces a 200 gap even before further discretionary purchases.

## Evaluation and limitations

The [verification report](VERIFICATION.md) records 21 passing automated checks and 15 expected live tool selections. These examples do not establish accuracy on arbitrary language. The agent plans once, requires a complete restatement for follow-ups and uses a limited record window. Physical voice input remains unverified. A single monthly target and aggregate upcoming amount simplify data entry but omit due dates. The local development server lacks production account recovery, rate limiting and encrypted storage.

Future work includes testing speech across devices, dated obligations, independent argument-level evaluation and integration with upstream cloud accounts.


