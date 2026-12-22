# Week 2 - Intelligent Bank Reconciliation

This extends the standalone AI Financial Operations Assistant with deterministic, explainable bank reconciliation.

## Features
- CSV bank statement import and searchable PDF statement import.
- Normalized dates, signed decimal amounts, currencies, descriptions, references, transaction IDs, and source locators.
- Separate mock ledger for invoices, receipts, payments, and bank-charge style entries.
- Exact matching first, then configurable date tolerance and deterministic description/reference support.
- One-to-many matching for split settlements.
- No cross-currency auto-match without explicit FX configuration.
- Ambiguous candidates routed to accountant review.
- Approval, rejection, audit history, double-match prevention, and reversal.
- 110 labeled bank transactions and automated evaluation.

## Run
```bash
source .venv/bin/activate
python -m pip install -r requirements_week2.txt
python demo_week2.py
python -m pytest
```

## Acceptance reporting
The evaluation writes `results/week2_evaluation_results.json` and reports high-confidence precision separately from coverage.
