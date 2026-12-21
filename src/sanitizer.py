import csv
import os
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation

VALID_CURRENCIES = {"BRL", "USD", "EUR"}
CLEAN_FIELDS = ["tx_id", "date", "user", "amount", "currency"]
REJECTED_FIELDS = CLEAN_FIELDS + ["reason"]


def load_transactions(path):
    """Read raw transactions from a CSV file."""
    with open(path, mode="r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def parse_date(value):
    """Return the date as YYYY-MM-DD, or None if it is not a valid date."""
    try:
        parsed = datetime.strptime(str(value or "").strip(), "%Y-%m-%d")
    except ValueError:
        return None
    return parsed.strftime("%Y-%m-%d")


def parse_amount(value):
    """Return the amount as a Decimal with 2 places, or None if invalid."""
    try:
        amount = Decimal(str(value or "").strip()).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None
    if not amount.is_finite():
        return None
    return amount


def clean_transactions(data):
    """Validate and normalize transactions.

    Returns (cleaned, rejected). Each rejected record keeps its original
    fields plus a "reason". The input records are never modified.
    """
    seen_ids = set()
    cleaned = []
    rejected = []

    for tx in data:
        tx_id = (tx.get("tx_id") or "").strip()
        user = " ".join((tx.get("user") or "").split()).title()
        currency = (tx.get("currency") or "").strip().upper()
        date = parse_date(tx.get("date"))
        amount = parse_amount(tx.get("amount"))

        reason = None
        if not tx_id:
            reason = "missing_id"
        elif tx_id in seen_ids:
            reason = "duplicate"
        elif amount is None or amount <= 0:
            reason = "invalid_amount"
        elif date is None:
            reason = "invalid_date"
        elif currency not in VALID_CURRENCIES:
            reason = "invalid_currency"
        elif not user:
            reason = "missing_user"

        if reason:
            rejected.append({**tx, "reason": reason})
            continue

        seen_ids.add(tx_id)
        cleaned.append(
            {
                "tx_id": tx_id,
                "date": date,
                "user": user,
                "amount": amount,
                "currency": currency,
            }
        )

    return cleaned, rejected


def export_to_csv(records, output_path, fieldnames):
    """Write records to a CSV file (header only if there are no records)."""
    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(output_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)


def summarize_rejections(rejected):
    """Count rejected records by reason."""
    return Counter(item["reason"] for item in rejected)


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_path = os.path.join(root, "data", "raw_transactions.csv")
    clean_path = os.path.join(root, "data", "cleaned_transactions.csv")
    rejected_path = os.path.join(root, "data", "rejected_transactions.csv")

    print("Running Banking Transaction Sanitizer...")
    raw_data = load_transactions(raw_path)
    clean_data, rejected_data = clean_transactions(raw_data)

    export_to_csv(clean_data, clean_path, CLEAN_FIELDS)
    export_to_csv(rejected_data, rejected_path, REJECTED_FIELDS)

    for item in clean_data:
        print(
            f"Approved: {item['tx_id']} | {item['date']} | {item['user']} | "
            f"{item['currency']} {item['amount']}"
        )

    print(f"\nProcessed {len(raw_data)} records")
    print(f"Valid: {len(clean_data)} -> data/cleaned_transactions.csv")
    print(f"Rejected: {len(rejected_data)} -> data/rejected_transactions.csv")
    for reason, count in sorted(summarize_rejections(rejected_data).items()):
        print(f"  - {reason}: {count}")
