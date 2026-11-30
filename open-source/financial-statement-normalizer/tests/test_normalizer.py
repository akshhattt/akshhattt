import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from normalizer import Mapping, normalize_csv, normalize_rows


class NormalizerTests(unittest.TestCase):
    def setUp(self):
        self.mapping = Mapping(
            amount_column="Amount",
            minor_unit_scale=2,
            currency_column="Currency",
            date_column="Date",
            id_column="TransactionID",
            description_column="Description",
        )

    def make_row(self, amount="123.45", currency="INR", date="2026-11-30"):
        return {
            "Amount": amount,
            "Currency": currency,
            "Date": date,
            "TransactionID": "txn-1",
            "Description": "Example row",
        }

    def test_exact_amount_conversion_and_negative_values(self):
        rows, summary = normalize_rows(
            [self.make_row(), self.make_row(amount="-0.50", date="2026-11-29")],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "12345")
        self.assertEqual(rows[0]["currency"], "INR")
        self.assertEqual(rows[1]["amount_minor"], "-50")
        self.assertEqual(summary.total_rows, 2)
        self.assertEqual(summary.rows_with_errors, 0)

    def test_large_values_are_converted_without_decimal_context_rounding(self):
        rows, _ = normalize_rows(
            [self.make_row(amount="123456789012345678901234.56")],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "12345678901234567890123456")

    def test_missing_amount_is_not_zero(self):
        rows, summary = normalize_rows(
            [self.make_row(amount="")],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "")
        self.assertEqual(rows[0]["validation_errors"], "missing_amount")
        self.assertEqual(summary.rows_with_errors, 1)

    def test_invalid_and_excess_precision_are_not_rounded(self):
        rows, _ = normalize_rows(
            [self.make_row(amount="not-money"), self.make_row(amount="1.001")],
            self.mapping,
        )
        self.assertEqual(rows[0]["amount_minor"], "")
        self.assertEqual(rows[0]["validation_errors"], "invalid_amount")
        self.assertEqual(rows[1]["amount_minor"], "")
        self.assertEqual(rows[1]["validation_errors"], "excess_precision")

    def test_date_must_be_strict_iso(self):
        rows, _ = normalize_rows(
            [self.make_row(date="30/11/2026")],
            self.mapping,
        )
        self.assertEqual(rows[0]["transaction_date"], "")
        self.assertEqual(rows[0]["validation_errors"], "invalid_date")

    def test_invalid_currency_is_flagged(self):
        rows, _ = normalize_rows(
            [self.make_row(currency="INR!")],
            self.mapping,
        )
        self.assertEqual(rows[0]["currency"], "")
        self.assertEqual(rows[0]["validation_errors"], "invalid_currency")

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

            with output.open("r", encoding="utf-8", newline="") as handle:
                result = next(csv.DictReader(handle))
            self.assertEqual(result["source_row"], "2")
            self.assertEqual(result["transaction_id"], "txn-1")
            self.assertEqual(result["amount_minor"], "2025")
            self.assertEqual(result["currency"], "INR")
            self.assertEqual(result["transaction_date"], "2026-11-30")
            self.assertEqual(result["description"], "Example")
            self.assertEqual(result["validation_errors"], "")


if __name__ == "__main__":
    unittest.main()
