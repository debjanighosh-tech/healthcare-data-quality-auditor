import pandas as pd

from src.bias_analysis.demographic_analysis import detect_demographic_columns
from src.data_quality.validation_rules import AGE_INTERVAL_PATTERN


def analyze_age_groups(df):
    """Summarize age distributions for either numeric ages or bracketed intervals like '[0-10)'."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    report_columns = ["Age Group", "Count", "Percentage"]
    demographic_columns = detect_demographic_columns(df)
    age_column = demographic_columns.get("age")

    if age_column is None:
        return pd.DataFrame(columns=report_columns)

    total = len(df)
    if total == 0:
        return pd.DataFrame(columns=report_columns)

    numeric_age = pd.to_numeric(df[age_column], errors="coerce")

    if numeric_age.notna().any():
        # Include 0 in Child (0-18) while excluding negative ages
        age_groups = pd.cut(
            numeric_age,
            bins=[0, 18, 35, 60, float("inf")],
            labels=[
                "Child (0-18)",
                "Young Adult (19-35)",
                "Adult (36-60)",
                "Senior (60+)",
            ],
            include_lowest=True,
        )
        counts = age_groups.value_counts(sort=False)
        report = pd.DataFrame({
            "Age Group": counts.index.astype(str),
            "Count": counts.astype(int).values,
        })
        report["Percentage"] = (report["Count"] / total * 100).round(2)
        return report

    # Fallback for pre-binned interval labels such as "[0-10)", "[10-20)", ...
    text_age = df[age_column].astype("string").str.strip()
    extracted = text_age.str.extract(AGE_INTERVAL_PATTERN)
    low_bounds = pd.to_numeric(extracted[0], errors="coerce")
    valid_intervals = text_age[low_bounds.notna()]

    if valid_intervals.empty:
        return pd.DataFrame(columns=report_columns)

    interval_df = pd.DataFrame({
        "Age Group": valid_intervals.values,
        "low": low_bounds[low_bounds.notna()].values,
    })
    counts_df = (
        interval_df.groupby(["low", "Age Group"], sort=True)
        .size()
        .reset_index(name="Count")
    )
    report = counts_df[["Age Group", "Count"]].copy()
    report["Percentage"] = (report["Count"] / total * 100).round(2)
    return report
