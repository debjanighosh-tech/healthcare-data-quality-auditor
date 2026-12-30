import pandas as pd

from src.data_quality.missing_values import get_missing_mask
from src.data_quality.validation_rules import AGE_INTERVAL_PATTERN, VALIDATION_RULES


def _parse_age_intervals(series):
    """Extract (low, high) numeric bounds from bracketed age strings like '[0-10)'."""
    text = series.astype("string")
    extracted = text.str.extract(AGE_INTERVAL_PATTERN)
    low = pd.to_numeric(extracted[0], errors="coerce")
    high = pd.to_numeric(extracted[1], errors="coerce")
    valid_interval = low.notna() & high.notna() & (low <= high)
    return low, high, valid_interval


def analyze_invalid_values(df):
    """Validate numeric types, numeric/interval ranges, and allowed categories."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    report_columns = ["Row Index", "Column", "Invalid Value", "Reason"]
    missing_mask = get_missing_mask(df)
    parts = []

    # 1. Numeric data type validation (also accepts valid bracketed intervals for 'age')
    for column in VALIDATION_RULES["numeric_columns"]:
        if column not in df.columns:
            continue

        not_missing = ~missing_mask[column]
        converted = pd.to_numeric(df[column], errors="coerce")
        invalid_mask = not_missing & converted.isna()

        if column.strip().lower() == "age" and invalid_mask.any():
            _, _, is_valid_interval = _parse_age_intervals(df.loc[invalid_mask, column])
            invalid_mask.loc[invalid_mask] = ~is_valid_interval

        if invalid_mask.any():
            parts.append(pd.DataFrame({
                "Row Index": df.index[invalid_mask],
                "Column": column,
                "Invalid Value": df.loc[invalid_mask, column].values,
                "Reason": "Expected a numeric value",
            }))

    # 2. Range validation (supports both numeric values and bracketed age intervals)
    for column, limits in VALIDATION_RULES["range"].items():
        if column not in df.columns:
            continue

        not_missing = ~missing_mask[column]
        min_value = limits.get("min")
        max_value = limits.get("max")

        values = pd.to_numeric(df[column], errors="coerce")
        invalid_mask = pd.Series(False, index=df.index)

        if min_value is not None:
            invalid_mask |= values.notna() & (values < min_value)
        if max_value is not None:
            invalid_mask |= values.notna() & (values > max_value)

        if column.strip().lower() == "age":
            non_numeric = not_missing & values.isna()
            if non_numeric.any():
                low, high, is_valid_interval = _parse_age_intervals(df.loc[non_numeric, column])
                range_bad = pd.Series(False, index=low.index)
                if min_value is not None:
                    range_bad |= is_valid_interval & (low < min_value)
                if max_value is not None:
                    range_bad |= is_valid_interval & (high > max_value)
                invalid_mask.loc[non_numeric] |= range_bad

        if invalid_mask.any():
            parts.append(pd.DataFrame({
                "Row Index": df.index[invalid_mask],
                "Column": column,
                "Invalid Value": df.loc[invalid_mask, column].values,
                "Reason": "Value outside configured range",
            }))

    # 3. Allowed values validation
    for column, allowed_values in VALIDATION_RULES["allowed_values"].items():
        if column not in df.columns:
            continue

        not_missing = ~missing_mask[column]
        invalid_mask = not_missing & ~df[column].isin(allowed_values)

        if invalid_mask.any():
            parts.append(pd.DataFrame({
                "Row Index": df.index[invalid_mask],
                "Column": column,
                "Invalid Value": df.loc[invalid_mask, column].values,
                "Reason": "Value not in allowed categories",
            }))

    if not parts:
        return pd.DataFrame(columns=report_columns)

    return pd.concat(parts, ignore_index=True)
