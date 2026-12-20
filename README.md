# Week 1 - AI Invoice & Vendor Bill Processing

Standalone prototype for converting invoices into validated draft vendor bills with traceable evidence.

## Features
- Structured invoice schema with supplier, invoice details, dates, currency, TRN, lines, discounts, tax and totals.
- Deterministic Decimal-based validation for line arithmetic, subtotal and grand total.
- Explicit missing-field and inconsistency findings; no guessing.
- Synthetic supplier register and chart-of-accounts suggestions.
- Duplicate detection.
- FastAPI upload endpoint and JSON response with evidence, findings, editable draft fields and approval status.
- 40 development invoices plus 10 held-out invoices.
- Evaluation script and pytest suite.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo_week1.py
python -m pytest
```

## API
```bash
uvicorn app.api:app --reload
```
Upload a `.txt` synthetic invoice to `POST /invoices` using multipart field `file`.

## Evaluation
The included fixtures are deterministic synthetic documents. The demo reports development and held-out exact-match accuracy and seeded-total detection. Production PDF/OCR/vision integration is intentionally represented by the ingestion boundary and should be added behind `invoice_extractor.py` without changing the validation contract.

## Standalone scope
No Arkan code, production ERP, databases, credentials, or financial accounts are required.
