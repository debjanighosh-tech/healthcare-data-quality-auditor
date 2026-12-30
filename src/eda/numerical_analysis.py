import pandas as pd


def analyze_numerical_data(df):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    numerical_df = df.select_dtypes(include="number")

    if numerical_df.empty:
        return pd.DataFrame()

    summary = numerical_df.describe().T

    return summary