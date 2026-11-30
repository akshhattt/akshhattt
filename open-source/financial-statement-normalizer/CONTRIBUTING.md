# Contributing

Thanks for considering a contribution.

## Before opening a pull request

1. Open an issue describing the use case or bug.
2. Keep input mappings explicit. Do not silently guess columns, currencies, dates or missing values.
3. Preserve source row numbers and surface validation failures.
4. Add or update unit tests for behavior changes.
5. Run the test suite:

   ```bash
   python -m unittest discover -s tests -v
   ```

## Scope

This project is a CSV normalizer, not an accounting or reconciliation engine. Contributions should keep the tool small, dependency-free and predictable. Do not include real customer statements, credentials or personal financial data in issues, tests or pull requests.
