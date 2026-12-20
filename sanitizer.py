import csv
import os
from datetime import datetime

RAW_DATA = [
    {"tx_id": "TX1001", "date": "2026-09-21", "user": "Lori James", "amount": "1500.50", "currency": "brl"},
    {"tx_id": "TX1002", "date": "2026-09-21", "user": "John Doe", "amount": " -250.00 ", "currency": "USD"},
    {"tx_id": "TX1001", "date": "2026-09-21", "user": "Lori James", "amount": "1500.50", "currency": "BRL"},
    {"tx_id": "TX1003", "date": "ERROR", "user": "Alice Smith", "amount": "5000.00", "currency": "EUR"},
    {"tx_id": "TX1004", "date": "2026-09-20", "user": "Bob Johnson", "amount": "0.00", "currency": "BRL"},
    {"tx_id": "TX1008", "date": "2026-09-21", "user": "Candance Bennet", "amount": "1500.50", "currency": "BRL"},
    {"tx_id": "TX1009", "date": "2026-09-21", "user": "Stefan Smith", "amount": " -790.00 ", "currency": "USD"},
    {"tx_id": "TX1010", "date": "2026-09-21", "user": "Diana Z.s", "amount": "5500.50", "currency": "BRL"},
    {"tx_id": "TX1007", "date": "ERROR", "user": "Gregory Lewis", "amount": "9990.00", "currency": "EUR"},
    {"tx_id": "TX1005", "date": "2026-09-20", "user": "Marina Johnson", "amount": "9.00", "currency": "BRL"},
]


def normalize_date(date_str):
    try:
        datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return date_str.strip()
    except (ValueError, AttributeError):
        return datetime.now().strftime("%Y-%m-%d")


def clean_transactions(data):
    seen_ids = set()
    cleaned_list = []

    for tx in data:
        tx_id = tx.get("tx_id", "").strip()
        if not tx_id or tx_id in seen_ids:
            continue

        try:
            tx_amount = round(float(str(tx.get("amount", "")).strip()), 2)
            if tx_amount <= 0:
                continue
        except ValueError:
            continue

        cleaned_tx = {
            "tx_id": tx_id,
            "date": normalize_date(tx.get("date")),
            "user": str(tx.get("user", "")).strip().title(),
            "amount": tx_amount,
            "currency": str(tx.get("currency", "")).strip().upper(),
        }

        seen_ids.add(tx_id)
        cleaned_list.append(cleaned_tx)

    return cleaned_list


def export_to_csv(records, output_path="data/cleaned_transactions.csv"):
    if not records:
        return
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fieldnames = ["tx_id", "date", "user", "amount", "currency"]
    with open(output_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    print("Running Banking Transaction Sanitizer...")
    clean_data = clean_transactions(RAW_DATA)
    export_to_csv(clean_data)
    for item in clean_data:
        print(f"Approved: {item['tx_id']} | {item['date']} | {item['user']} | {item['currency']} {item['amount']:.2f}")
    print(f"\nExported {len(clean_data)} valid records to data/cleaned_transactions.csv")
