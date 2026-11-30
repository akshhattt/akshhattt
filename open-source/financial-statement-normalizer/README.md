# Financial Statement Normalizer

A small, dependency-free Python utility for converting a mapped financial CSV export into a consistent row format.

It is deliberately conservative: it does not guess column names, infer missing amounts, silently round money, or guess ambiguous date formats.

## What it does

- Reads UTF-8 or UTF-8-with-BOM CSV files.
- Uses explicit column mappings supplied by the caller.
- Converts decimal amounts to integer minor units using Python's `Decimal`.
- Rejects amounts that contain more precision than the chosen minor-unit scale.
- Preserves missing amounts as empty values and flags them.
- Accepts dates only in strict `YYYY-MM-DD` form.
- Preserves row order and records the original CSV row number.
- Writes a normalized CSV and reports rows with validation issues.

## Requirements

- Python 3.10+
- No third-party packages

## Usage

```bash
python normalizer.py \
  --input examples/transactions.csv \
  --output normalized.csv \
  --amount-column Amount \
  --minor-unit-scale 2 \
  --currency-column Currency \
  --date-column Date \
  --id-column TransactionID \
  --description-column Description
```

Only `--input`, `--output`, `--amount-column` and `--minor-unit-scale` are required. Supply the optional mapping flags only when those source columns exist.

The scale is explicit because currencies do not all use the same number of minor-unit digits. For example, a scale of 2 converts 123.45 into 12345. The utility does not infer a currency scale.

## Output columns

| Column | Meaning |
|---|---|
| `source_row` | Original CSV row number, including the header as row 1 |
| `transaction_id` | Mapped identifier, or blank when not provided |
| `amount_minor` | Exact integer amount in the selected minor-unit scale, or blank |
| `currency` | Mapped three-letter code, or blank |
| `transaction_date` | Valid ISO date, or blank |
| `description` | Mapped description, or blank |
| `validation_errors` | Semicolon-separated issue codes, empty when valid |

## Validation behavior

- Empty amount: `missing_amount`; output amount remains blank.
- Invalid decimal: `invalid_amount`; amount remains blank.
- Amount with excess precision for the chosen scale: `excess_precision`; amount remains blank.
- Empty mapped date: `missing_date`; date remains blank.
- Invalid or non-ISO date: `invalid_date`; date remains blank.
- Invalid currency code: `invalid_currency`; currency remains blank.
- A malformed CSV row with extra fields is retained with `extra_fields`.

Rows with issues are still written so they can be reviewed. The command exits with status 2 when any row has validation issues, and status 0 when all rows pass. Configuration or input errors exit with status 1.

## Try the synthetic example

From this directory, run:

```bash
python normalizer.py \\
  --input examples/transactions.csv \\
  --output normalized.csv \\
  --amount-column Amount \\
  --minor-unit-scale 2 \\
  --currency-column Currency \\
  --date-column Date \\
  --id-column TransactionID \\
  --description-column Description
```

The example file contains synthetic transactions only. Delete the generated `normalized.csv` after reviewing it; it is not committed to the repository.

## Tests

Run:

```bash
python -m unittest discover -s tests -v
```

## License

The utility code in this directory is released under the MIT License. See [LICENSE](LICENSE).

## Scope and limitations

This is a CSV row normalizer, not an accounting system or reconciliation engine. It does not identify duplicate transactions, match settlements, determine tax treatment, validate bank balances or make financial decisions. Review normalized output before using it in another system.

Use synthetic or appropriately authorized data. Do not commit customer statements, credentials or personally identifiable financial information.
