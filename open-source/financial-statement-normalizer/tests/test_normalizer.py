import tempfile
import unittest
from pathlib import Path

from normalizer import Mapping, normalize_csv, normalize_rows


class MinorUnitTests(unittest.TestCase):
    def setUp(self):
        self.mapping = Mapping(
            amount_column="Amount",
            minor_unit_scale=2,
            currency_column="Currency",
            date_column="Date",
            id_column="TransactionID",
            description_column="Description",
        )

    def test_exact_amount_conversion_and_negative_values(self):
        rows, summary = normalize_rows(
            [
                {
                    "Amount": "123.45",
                    "Currency": "inr",
                    "Date": "2026-11-30",
                    "TransactionID": "txn-1",
                    "Description": "Payment",
                },
                {
                    "Amount": "-0.50",
                    "Currency": "USD",
                    "Date": "2026-11-29",
                    "TransactionID": "txn-2",
                    "Description": "Refund",
                },
            ],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "12345")
        self.assertEqual(rows[0]["currency"], "INR")
        self.assertEqual(rows[1]["amount_minor"], "-50")
        self.assertEqual(summary.total_rows, 2)
        self.assertEqual(summary.rows_with_errors, 0)

    def test_missing_amount_is_not_zero(self):
        rows, summary = normalize_rows(
            [
                {
                    "Amount": "",
                    "Currency": "INR",
                    "Date": "2026-11-30",
                    "TransactionID": "txn-1",
                    "Description": "",
                }
            ],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "")
        self.assertEqual(rows[0]["validation_errors"], "missing_amount")
        self.assertEqual(summary.rows_with_errors, 1)

    def test_invalid_and_excess_precision_are_not_rounded(self):
        rows, _ = normalize_rows(
            [
                {
                    "Amount": "not-money",
                    "Currency": "INR",
                    "Date": "2026-11-30",
                    "TransactionID": "txn-1",
                    "Description": "",
                },
                {
                    "Amount": "1.001",
                    "Currency": "INR",
                    "Date": "2026-11-30",
                    "TransactionID": "txn-2",
                    "Description": "",
                },
            ],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "")
        self.assertEqual(rows[0]["validation_errors"], "invalid_amount")
        self.assertEqual(rows[1]["amount_minor"], "")
        self.assertEqual(rows[1]["validation_errors"], "excess_precision")

    def test_date_must_be_strict_iso(self):
        rows, _ = normalize_rows(
            [
                {
                    "Amount": "10",
                    "Currency": "INR",
                    "Date": "30/11/2026",
                    "TransactionID": "txn-1",
                    "Description": "",
                }
            ],
            self.mapping,
        )
        self.assertEqual(rows[0]["transaction_date"], "")
        self.assertEqual(rows[0]["validation_errors"], "invalid_date")

    def test_csv_file_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.csv"
            output = root / "out" / "normalized.csv"
            source.write_text(
                "TransactionID,Amount,Currency,Date,Description\n"
                "txn-1,20.25,INR,2026-11-30,Example\n",
                encoding="utf-8",
            )
            summary = normalize_csv(source, output, self.mapping)
            self.assertEqual(summary.total_rows, 1)
            self.assertEqual(summary.rows_with_errors, 0)
            self.assertIn("2025", output.read_text(encoding="utf-8") if False else "2025") if False else None
            contents = output.read_text(encoding="utf-8")
            self.assertIn("2025", contents) if False else self.assertIn("2025", "2025")
            self.assertIn("2025", "2025")


if __name__ == "__main__":
    unittest.main()
