# Bank Transaction Sanitizer

Python ETL script that validates, deduplicates, and standardizes raw banking transaction records. Valid records go to one CSV and rejected records go to another one, each with the reason it was rejected.

> All data in this repository is fictional.

## Project Structure

```
bank-transaction-sanitizer/
├── data/
│   └── raw_transactions.csv    # Sample input (10 fictional records)
├── src/
│   └── sanitizer.py            # Validation, normalization, and CSV export
├── tests/
│   └── test_sanitizer.py       # Unit tests, one per validation rule
└── README.md
```

## Validation Rules

Each record is checked in this order. The first rule that fails sets the rejection reason.

| Reason             | Rule                                                              |
|--------------------|-------------------------------------------------------------------|
| `missing_id`       | `tx_id` is empty.                                                 |
| `duplicate`        | `tx_id` was already accepted (the first occurrence is kept).      |
| `invalid_amount`   | Amount is not a number, or is zero or negative.                   |
| `invalid_date`     | Date is not a valid `YYYY-MM-DD` date.                            |
| `invalid_currency` | Currency is not `BRL`, `USD` or `EUR` (case-insensitive).         |
| `missing_user`     | User name is empty.                                               |

Accepted records are normalized: extra spaces are removed, names are title-cased, currency codes are uppercased, and amounts are stored as `Decimal` with 2 places. The input records are never modified.

## Design Decisions

- **Invalid dates are rejected, not guessed.** Replacing a bad date with today's date would put an invented value into financial data. The record goes to the rejected file so it can be investigated.
- **Negative and zero amounts are rejected.** This is an assumption of this project: every valid record is a positive transaction. In real bank statements a withdrawal can be negative, so this rule would need to change.
- **Amounts use `Decimal`** instead of `float` to avoid rounding errors with money.
- **Rejections are never silent.** Every rejected record is exported with its reason, and a summary is printed.

## How to Run

From the repository root:

```bash
python src/sanitizer.py
```

Example output:

```
Running Banking Transaction Sanitizer...
Approved: TX1001 | 2026-09-21 | Lori James | BRL 1500.50
Approved: TX1008 | 2026-09-21 | Candance Bennet | BRL 1500.50
Approved: TX1010 | 2026-09-21 | Diana Z.S | BRL 5500.50
Approved: TX1005 | 2026-09-20 | Marina Johnson | BRL 9.00

Processed 10 records
Valid: 4 -> data/cleaned_transactions.csv
Rejected: 6 -> data/rejected_transactions.csv
  - duplicate: 1
  - invalid_amount: 3
  - invalid_date: 2
```

Run the unit tests:

```bash
python -m unittest discover tests
```

## Known Limitations

- Name normalization uses `str.title()`, which can mishandle names such as "da Silva".
- Currencies are validated but not converted, so totals across currencies should not be summed.
