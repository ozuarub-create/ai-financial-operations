# Week 2 Matching Rules
1. Exact: same currency, exact Decimal amount, same date, normalized reference equal. High confidence.
2. Tolerance: same currency/amount, within configured date tolerance, with reference or description support. Medium confidence.
3. Split/one-to-many: exact sum of 2-3 eligible ledger entries, same currency, within date tolerance. Review required.
4. Ambiguity: multiple equally valid candidates are never auto-approved; review required.
5. Cross-currency: blocked unless explicit FX data exists; the prototype still avoids high-confidence auto-conversion.
6. Approved bank transactions and ledger entries cannot be matched twice.
