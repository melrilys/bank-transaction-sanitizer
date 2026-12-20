import unittest
from src.sanitizer import clean_transactions


class TestBankTransactionSanitizer(unittest.TestCase):
    def test_clean_transactions_rules(self):
        sample = [
            {"tx_id": "TX01", "date": "2026-09-21", "user": " lori james ", "amount": "1500.50", "currency": "brl"},
            {"tx_id": "TX01", "date": "2026-09-21", "user": " lori james ", "amount": "1500.50", "currency": "brl"},
            {"tx_id": "TX02", "date": "2026-09-21", "user": "John Doe", "amount": "-250.00", "currency": "USD"},
            {"tx_id": "TX03", "date": "ERROR", "user": "alice smith", "amount": "500.00", "currency": "eur"},
            {"tx_id": "TX04", "date": "2026-09-21", "user": "Bob", "amount": "invalid", "currency": "BRL"},
        ]
        result = clean_transactions(sample)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["user"], "Lori James")
        self.assertEqual(result[0]["amount"], 1500.50)
        self.assertEqual(result[0]["currency"], "BRL")
        self.assertNotEqual(result[1]["date"], "ERROR")
        self.assertEqual(sample[1]["date"], "2026-09-21")


if __name__ == "__main__":
    unittest.main()
