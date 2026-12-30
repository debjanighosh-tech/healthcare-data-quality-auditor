import pandas as pd


def detect_outliers(df):
    """Detect IQR outliers in numerical columns (skipping zero-IQR sparse columns)."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    report_columns = [
        "Column",
        "Row Index",
        "Outlier Value",
        "Lower Limit",
        "Upper Limit",
    ]
    numerical_df = df.select_dtypes(include="number")
    parts = []

    for column in numerical_df.columns:
        series = numerical_df[column]
        values = series.dropna()

        if values.empty:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        # Skip constant/heavily skewed zero-IQR columns where every non-majority value is flagged
        if iqr == 0:
            continue

        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)

        outlier_mask = (series < lower_limit) | (series > upper_limit)
        outlier_mask = outlier_mask.fillna(False).astype(bool)

        if outlier_mask.any():
            parts.append(pd.DataFrame({
                "Column": column,
                "Row Index": df.index[outlier_mask],
                "Outlier Value": series[outlier_mask].values,
                "Lower Limit": round(float(lower_limit), 2),
                "Upper Limit": round(float(upper_limit), 2),
            }))

    if not parts:
        return pd.DataFrame(columns=report_columns)

    return pd.concat(parts, ignore_index=True)
