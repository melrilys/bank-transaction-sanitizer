import unittest
from decimal import Decimal

from src.sanitizer import clean_transactions, summarize_rejections


def make_tx(**overrides):
    """Build a valid raw transaction; override fields to create edge cases."""
    tx = {
        "tx_id": "TX01",
        "date": "2026-09-21",
        "user": "Lori James",
        "amount": "1500.50",
        "currency": "BRL",
    }
    tx.update(overrides)
    return tx


class TestCleanTransactions(unittest.TestCase):
    def test_valid_transaction_is_kept(self):
        cleaned, rejected = clean_transactions([make_tx()])
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(rejected, [])

    def test_duplicate_ids_keep_only_the_first(self):
        data = [make_tx(), make_tx()]
        cleaned, rejected = clean_transactions(data)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(rejected[0]["reason"], "duplicate")

    def test_missing_id_is_rejected(self):
        cleaned, rejected = clean_transactions([make_tx(tx_id="  ")])
        self.assertEqual(cleaned, [])
        self.assertEqual(rejected[0]["reason"], "missing_id")

    def test_negative_amount_is_rejected(self):
        cleaned, rejected = clean_transactions([make_tx(amount=" -250.00 ")])
        self.assertEqual(cleaned, [])
        self.assertEqual(rejected[0]["reason"], "invalid_amount")

    def test_zero_amount_is_rejected(self):
        _, rejected = clean_transactions([make_tx(amount="0.00")])
        self.assertEqual(rejected[0]["reason"], "invalid_amount")

    def test_non_numeric_amount_is_rejected(self):
        _, rejected = clean_transactions([make_tx(amount="invalid")])
        self.assertEqual(rejected[0]["reason"], "invalid_amount")

    def test_amount_with_spaces_is_parsed_as_decimal(self):
        cleaned, _ = clean_transactions([make_tx(amount="  1500.5 ")])
        self.assertEqual(cleaned[0]["amount"], Decimal("1500.50"))

    def test_invalid_date_is_rejected_not_invented(self):
        cleaned, rejected = clean_transactions([make_tx(date="ERROR")])
        self.assertEqual(cleaned, [])
        self.assertEqual(rejected[0]["reason"], "invalid_date")

    def test_unknown_currency_is_rejected(self):
        _, rejected = clean_transactions([make_tx(currency="XYZ")])
        self.assertEqual(rejected[0]["reason"], "invalid_currency")

    def test_missing_user_is_rejected(self):
        _, rejected = clean_transactions([make_tx(user="   ")])
        self.assertEqual(rejected[0]["reason"], "missing_user")

    def test_user_and_currency_are_normalized(self):
        cleaned, _ = clean_transactions([make_tx(user="  lori   james ", currency="brl")])
        self.assertEqual(cleaned[0]["user"], "Lori James")
        self.assertEqual(cleaned[0]["currency"], "BRL")

    def test_input_records_are_not_modified(self):
        data = [make_tx(user=" lori james ", currency="brl"), make_tx(date="ERROR", tx_id="TX02")]
        clean_transactions(data)
        self.assertEqual(data[0]["user"], " lori james ")
        self.assertEqual(data[0]["currency"], "brl")
        self.assertEqual(data[1]["date"], "ERROR")
        self.assertNotIn("reason", data[1])

    def test_empty_input_returns_empty_lists(self):
        self.assertEqual(clean_transactions([]), ([], []))

    def test_rejection_summary_counts_reasons(self):
        data = [
            make_tx(),
            make_tx(),
            make_tx(tx_id="TX02", amount="-1"),
            make_tx(tx_id="TX03", amount="0"),
        ]
        _, rejected = clean_transactions(data)
        summary = summarize_rejections(rejected)
        self.assertEqual(summary["duplicate"], 1)
        self.assertEqual(summary["invalid_amount"], 2)


if __name__ == "__main__":
    unittest.main()
