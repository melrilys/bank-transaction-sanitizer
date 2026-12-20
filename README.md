# Bank Transaction Sanitizer

Python ETL script designed to validate, deduplicate, and standardize raw banking transaction records before exporting them to CSV for downstream analysis.

## Project Structure

```text
bank-transaction-sanitizer/
├── src/
│   └── sanitizer.py        # Validation, normalization, and CSV export logic
├── tests/
│   └── test_sanitizer.py   # Unit tests covering deduplication and edge cases
└── README.md
```

## Validation Rules

1. **Deduplication:** Filters out repeated or empty transaction IDs (`seen_ids`) without mutating the source records.
2. **Amount Validation:** Strips whitespace, converts values to `float`, and discards negative, zero, or non-numeric entries.
3. **Date Recovery:** Validates `YYYY-MM-DD` strings and replaces corrupted dates (such as `"ERROR"`) with the current processing date.
4. **Text & Currency Normalization:** Applies title casing to customer names and uppercases currency codes (`BRL`, `USD`, `EUR`).
5. **CSV Output:** Writes approved transactions to `data/cleaned_transactions.csv`.

## How to Run

Execute the sanitizer from the root directory:

```bash
python src/sanitizer.py
```

Run the unit tests:

```bash
python -m unittest discover tests
```
