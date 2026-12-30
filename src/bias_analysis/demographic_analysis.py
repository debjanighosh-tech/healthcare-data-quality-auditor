
import pandas as pd


def detect_demographic_columns(df):

    # Validate input
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    # Possible column names for each demographic feature
    demographic_aliases = {
        "gender": ["gender", "sex"],
        "age": ["age", "age_group", "age group"],
        "race": ["race", "ethnicity"]
    }

    detected_columns = {}

    # Convert column names to lowercase for matching
    column_lookup = {
        str(column).strip().lower(): column
        for column in df.columns
    }

    # Search for available demographic columns
    for demographic, aliases in demographic_aliases.items():

        for alias in aliases:

            if alias in column_lookup:
                detected_columns[demographic] = column_lookup[alias]
                break

    return detected_columns


def analyze_demographic_distribution(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    demographic_columns = detect_demographic_columns(df)

    findings = []

    for demographic, column in demographic_columns.items():

        value_counts = df[column].value_counts(dropna=False)

        for category, count in value_counts.items():

            percentage = (count / len(df)) * 100 if len(df) > 0 else 0

            findings.append({
                "Demographic": demographic,
                "Category": category,
                "Count": int(count),
                "Percentage": round(percentage, 2)
            })

    return pd.DataFrame(findings)

