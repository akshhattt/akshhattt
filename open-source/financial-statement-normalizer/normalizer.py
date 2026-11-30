#!/usr/bin/env python3
"""Normalize explicitly mapped financial CSV columns without guessing values."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Sequence


OUTPUT_FIELDS = [
    "source_row",
    "transaction_id",
    "amount_minor",
    "currency",
    "transaction_date",
    "description",
    "validation_errors",
]


@dataclass(frozen=True)
class Mapping:
    amount_column: str
    minor_unit_scale: int
    currency_column: str | None = None
    date_column: str | None = None
    id_column: str | None = None
    description_column: str | None = None


@dataclass
class NormalizationSummary:
    total_rows: int = 0
    rows_with_errors: int = 0


def _required_columns(mapping: Mapping) -> list[str]:
    columns = [
        mapping.amount_column,
        mapping.currency_column,
        mapping.date_column,
        mapping.id_column,
        mapping.description_column,
    ]
    return [column for column in columns if column]


def _minor_units(raw_amount: str, scale: int) -> tuple[str, str | None]:
    value_text = raw_amount.strip()
    if not value_text:
        return "", "missing_amount"

    try:
        amount = Decimal(value_text)
    except InvalidOperation:
        return "", "invalid_amount"

    if not amount.is_finite():
        return "", "invalid_amount"

    sign, digits, exponent = amount.as_tuple()
    if len(digits) > 38 or abs(exponent) > 18:
        return "", "invalid_amount"

    unscaled = int("".join(str(digit) for digit in digits) or "0")
    shift = exponent + scale

    # Build minor units using integer arithmetic, avoiding Decimal context
    # rounding for large values. Never silently round excess fractional digits.
    if shift >= 0:
        if len(str(unscaled)) + shift > 38:
            return "", "invalid_amount"
        minor_units = unscaled * (10 ** shift)
    else:
        divisor_power = -shift
        if divisor_power > 38:
            return "", "excess_precision"
        divisor = 10 ** divisor_power
        if unscaled % divisor != 0:
            return "", "excess_precision"
        minor_units = unscaled // divisor

    if sign:
        minor_units = -minor_units
    return str(minor_units), None


def _currency(raw_currency: str) -> tuple[str, str | None]:
    value = raw_currency.strip().upper()
    if not value:
        return "", None
    if not re.fullmatch(r"[A-Z]{3}", value):
        return "", "invalid_currency"
    return value, None


def _iso_date(raw_date: str) -> tuple[str, str | None]:
    value = raw_date.strip()
    if not value:
        return "", "missing_date"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return "", "invalid_date"
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        return "", "invalid_date"
    if parsed.isoformat() != value:
        return "", "invalid_date"
    return value, None


def normalize_rows(
    rows: Iterable[dict[str, str | None]],
    mapping: Mapping,
    first_source_row: int = 2,
) -> tuple[list[dict[str, str]], NormalizationSummary]:
    """Normalize already-parsed CSV rows, retaining invalid rows for review."""
    normalized: list[dict[str, str]] = []
    summary = NormalizationSummary()

    for source_row, row in enumerate(rows, start=first_source_row):
        summary.total_rows += 1
        errors: list[str] = []

        raw_amount = row.get(mapping.amount_column) or ""
        amount_minor, amount_error = _minor_units(
            raw_amount, mapping.minor_unit_scale
        )
        if amount_error:
            errors.append(amount_error)

        currency = ""
        if mapping.currency_column:
            currency, currency_error = _currency(
                row.get(mapping.currency_column) or ""
            )
            if currency_error:
                errors.append(currency_error)

        transaction_date = ""
        if mapping.date_column:
            transaction_date, date_error = _iso_date(
                row.get(mapping.date_column) or ""
            )
            if date_error:
                errors.append(date_error)

        # Extra values are kept visible as a validation issue. DictReader
        # stores them under the None key when a row has more cells than headers.
        if None in row:
            errors.append("extra_fields")

        output = {
            "source_row": str(source_row),
            "transaction_id": (
                (row.get(mapping.id_column) or "").strip()
                if mapping.id_column
                else ""
            ),
            "amount_minor": amount_minor,
            "currency": currency,
            "transaction_date": transaction_date,
            "description": (
                (row.get(mapping.description_column) or "").strip()
                if mapping.description_column
                else ""
            ),
            "validation_errors": ";".join(errors),
        }
        normalized.append(output)

        if errors:
            summary.rows_with_errors += 1

    return normalized, summary


def normalize_csv(
    input_path: Path,
    output_path: Path,
    mapping: Mapping,
) -> NormalizationSummary:
    """Read, validate and write a CSV export using explicit source mappings."""
    if not 0 <= mapping.minor_unit_scale <= 6:
        raise ValueError("minor-unit scale must be between 0 and 6")

    with input_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames:
            raise ValueError("input CSV is empty or has no header row")

        headers = reader.fieldnames
        if any(not header or not header.strip() for header in headers):
            raise ValueError("input CSV contains an empty column name")
        if len(headers) != len(set(headers)):
            raise ValueError("input CSV contains duplicate column names")

        missing = [name for name in _required_columns(mapping) if name not in headers]
        if missing:
            raise ValueError("mapped column(s) not found: " + ", ".join(missing))

        rows, summary = normalize_rows(reader, mapping)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Normalize a mapped financial CSV without guessing values."
    )
    parser.add_argument("--input", required=True, type=Path, help="source CSV path")
    parser.add_argument("--output", required=True, type=Path, help="normalized CSV path")
    parser.add_argument(
        "--amount-column", required=True, help="exact source amount header"
    )
    parser.add_argument(
        "--minor-unit-scale",
        required=True,
        type=int,
        help="explicit number of minor-unit digits (0 to 6); e.g. 2 for cents/paise",
    )
    parser.add_argument("--currency-column", help="exact source currency header")
    parser.add_argument("--date-column", help="exact source ISO date header")
    parser.add_argument("--id-column", help="exact source transaction ID header")
    parser.add_argument(
        "--description-column", help="exact source description header"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    mapping = Mapping(
        amount_column=args.amount_column,
        minor_unit_scale=args.minor_unit_scale,
        currency_column=args.currency_column,
        date_column=args.date_column,
        id_column=args.id_column,
        description_column=args.description_column,
    )

    try:
        summary = normalize_csv(args.input, args.output, mapping)
    except (OSError, csv.Error, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(
        f"Processed {summary.total_rows} row(s); "
        f"{summary.rows_with_errors} row(s) need review. "
        f"Output: {args.output}"
    )
    return 2 if summary.rows_with_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
