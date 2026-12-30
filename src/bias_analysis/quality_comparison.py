import pandas as pd

from src.data_quality.missing_values import get_missing_mask


def compare_data_quality_by_group(df, group_column, invalid_report):
    """Compare missing cell rates and invalid record rates across demographic groups."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if group_column not in df.columns:
        raise ValueError(f"Column '{group_column}' does not exist.")

    if not isinstance(invalid_report, pd.DataFrame):
        raise TypeError("Invalid report must be a pandas DataFrame.")

    if invalid_report.empty and "Row Index" not in invalid_report.columns:
        invalid_report = pd.DataFrame(columns=["Row Index"])
    elif "Row Index" not in invalid_report.columns:
        raise ValueError("Invalid report must contain 'Row Index'.")

    report_columns = [
        "Group Column",
        "Group",
        "Total Records",
        "Missing Cells",
        "Missing Percentage",
        "Invalid Records",
        "Invalid Record Percentage",
    ]

    missing_mask = get_missing_mask(df)
    invalid_row_indices = set(invalid_report["Row Index"].dropna())
    num_columns = len(df.columns)
    findings = []

    for group, group_df in df.groupby(group_column, dropna=False):
        total_records = len(group_df)
        missing_cells = int(missing_mask.loc[group_df.index].values.sum())
        total_cells = total_records * num_columns

        missing_percentage = (
            missing_cells / total_cells * 100
            if total_cells > 0 else 0.0
        )

        invalid_records = sum(1 for idx in group_df.index if idx in invalid_row_indices)
        invalid_percentage = (
            invalid_records / total_records * 100
            if total_records > 0 else 0.0
        )

        findings.append({
            "Group Column": group_column,
            "Group": group,
            "Total Records": total_records,
            "Missing Cells": missing_cells,
            "Missing Percentage": round(missing_percentage, 2),
            "Invalid Records": int(invalid_records),
            "Invalid Record Percentage": round(invalid_percentage, 2),
        })

    return pd.DataFrame(findings, columns=report_columns)
