
import pandas as pd


def analyze_duplicate_records(df):

    # Validate input
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    # Identify duplicate rows
    duplicate_mask = df.duplicated(keep="first")

    # Count duplicate rows
    duplicate_count = int(duplicate_mask.sum())

    # Calculate duplicate percentage
    if len(df) > 0:
        duplicate_percentage = (duplicate_count / len(df)) * 100
    else:
        duplicate_percentage = 0

    # Prepare summary report
    report = pd.DataFrame({
        "Metric": [
            "Total Records",
            "Duplicate Records",
            "Duplicate Percentage"
        ],
        "Value": [
            len(df),
            duplicate_count,
            round(duplicate_percentage, 2)
        ]
    })

    return report
