import pandas as pd

from src.data_quality.missing_values import get_missing_mask


def analyze_missing_by_group(df, group_column):
    """Report missing value counts and percentages per column within each group."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if group_column not in df.columns:
        raise ValueError(f"Column '{group_column}' does not exist.")

    report_columns = [
        "Group Column",
        "Group",
        "Analyzed Column",
        "Missing Count",
        "Total Records",
        "Missing Percentage",
    ]

    missing_mask = get_missing_mask(df)
    grouped = missing_mask.groupby(df[group_column], dropna=False)
    group_sizes = grouped.size()
    missing_by_group = grouped.sum()
    col_names = list(missing_by_group.columns)

    findings = []

    for group, total_records, counts in zip(
        missing_by_group.index,
        group_sizes.values,
        missing_by_group.itertuples(index=False, name=None),
    ):
        total_int = int(total_records)
        for column, count in zip(col_names, counts):
            count_int = int(count)
            if count_int > 0:
                findings.append({
                    "Group Column": group_column,
                    "Group": group,
                    "Analyzed Column": column,
                    "Missing Count": count_int,
                    "Total Records": total_int,
                    "Missing Percentage": round(
                        count_int / total_int * 100, 2
                    ) if total_int > 0 else 0.0,
                })

    return pd.DataFrame(findings, columns=report_columns)
