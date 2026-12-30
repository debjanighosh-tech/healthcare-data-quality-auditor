import pandas as pd

from src.data_quality.missing_values import MISSING_PLACEHOLDERS


def analyze_inconsistent_values(df):
    """Find text values that differ only by casing or surrounding whitespace."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    findings = []
    text_columns = df.select_dtypes(include=["object", "string"])

    for column in text_columns.columns:
        # Filter to string values before deduplicating (handles mixed object columns safely)
        series = text_columns[column]
        str_series = series[series.map(lambda v: isinstance(v, str))]
        unique_values = str_series.unique()
        groups = {}

        for value in unique_values:
            cleaned = value.strip().lower()
            if cleaned in MISSING_PLACEHOLDERS:
                continue

            groups.setdefault(cleaned, set()).add(value)

        for values in groups.values():
            if len(values) > 1:
                for value in sorted(values):
                    findings.append({
                        "Column": column,
                        "Inconsistent Value": value,
                        "Reason": "Different formatting of the same text value",
                    })

    return pd.DataFrame(
        findings,
        columns=["Column", "Inconsistent Value", "Reason"],
    )
