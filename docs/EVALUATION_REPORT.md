# Week 1 Evaluation Report

- Development set: 40 synthetic invoices.
- Held-out set: 10 synthetic invoices reserved separately.
- Core fields: supplier, invoice number, invoice date, due date, currency, TRN, subtotal, tax total, grand total.
- Metric: exact string match against frozen references.
- Seeded inconsistent totals are evaluated separately and must all be flagged.
- Failure cases are written explicitly by the evaluation function.
