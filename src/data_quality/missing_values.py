import pandas as pd

MISSING_PLACEHOLDERS = {"", "?"}


def get_missing_mask(df):
    """Return a boolean DataFrame marking NaN, blank/whitespace, and '?' cells."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    missing_mask = df.isna().copy()
    text_columns = df.select_dtypes(include=["object", "string"])

    for col in text_columns.columns:
        series = text_columns[col]
        if series.empty:
            continue

        # Safely coerce string values only, avoiding .str AttributeError on mixed object columns
        is_str = series.map(lambda v: isinstance(v, str))
        if not is_str.any():
            continue

        stripped = series.where(is_str).astype("string").str.strip()
        placeholder_mask = stripped.isin(MISSING_PLACEHOLDERS).fillna(False).astype(bool)
        missing_mask[col] = missing_mask[col] | placeholder_mask

    return missing_mask


def analyze_missing_values(df):
    """Analyze missing, blank/whitespace, and placeholder ('?') values per column."""
    missing_mask = get_missing_mask(df)
    missing_count = missing_mask.sum()

    if len(df) > 0:
        missing_percentage = (missing_count / len(df)) * 100
    else:
        missing_percentage = missing_count * 0.0

    report = pd.DataFrame({
        "Column": df.columns,
        "Missing Count": missing_count.astype(int).values,
        "Missing Percentage": missing_percentage.round(2).values,
    })

    report["Has Missing Values"] = report["Missing Count"] > 0
    return report
