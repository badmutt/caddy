# Feature: complete numeric CSV summaries

`csvstats.summarize_numeric(rows, column)` currently returns count/min/max for a numeric column.

Add the missing `mean` field and make parsing robust:

- Return `{"count": 0, "min": None, "max": None, "mean": None}` when no usable numeric values exist.
- Ignore rows where the requested column is missing or blank.
- Convert numeric strings to floats.
- Raise `ValueError` when a present, non-blank value is not numeric.
- Preserve the existing function name and argument order.
