import pandas as pd

from src.data_quality.missing_values import get_missing_mask
from src.eda.numerical_analysis import analyze_numerical_data


def get_dataset_info(df):
    """Return high-level shape, duplicate, and memory metrics for a DataFrame."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    return {
        "Total Rows": df.shape[0],
        "Total Columns": df.shape[1],
        "Total Cells": df.size,
        "Duplicate Records": int(df.duplicated().sum()),
        "Memory Usage (MB)": round(
            df.memory_usage(deep=True).sum() / (1024 ** 2), 2
        ),
    }


def get_column_info(df):
    """Return per-column dtype, non-null count, and missing count (including blanks/'?')."""
    missing_mask = get_missing_mask(df)
    missing_counts = missing_mask.sum().astype(int).values
    non_null_counts = len(df) - missing_counts

    return pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Non-Null Count": non_null_counts,
        "Missing Count": missing_counts,
    })


def get_statistical_summary(df):
    """Return descriptive statistics for numerical columns."""
    return analyze_numerical_data(df)
