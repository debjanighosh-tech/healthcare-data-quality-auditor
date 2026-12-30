import pandas as pd


def analyze_categorical_data(df):
    """Compute value counts and percentages for categorical/text columns."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    report_columns = ["Column", "Category", "Count", "Percentage"]
    categorical_df = df.select_dtypes(include=["object", "category", "string"])
    total_rows = len(df)

    if categorical_df.empty or total_rows == 0:
        return pd.DataFrame(columns=report_columns)

    findings = []

    for column in categorical_df.columns:
        value_counts = categorical_df[column].value_counts(dropna=False)

        for category, count in value_counts.items():
            percentage = (count / total_rows) * 100
            findings.append({
                "Column": column,
                "Category": category,
                "Count": int(count),
                "Percentage": round(percentage, 2),
            })

    return pd.DataFrame(findings, columns=report_columns)
