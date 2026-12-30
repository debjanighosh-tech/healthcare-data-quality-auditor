import matplotlib.pyplot as plt
import pandas as pd


def plot_histogram(df, column):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if column not in df.columns:
        raise ValueError(f"Column '{column}' does not exist.")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError("Histogram requires a numerical column.")

    values = df[column].dropna()

    if values.empty:
        raise ValueError("No valid numerical data available.")

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.hist(values, bins=10, edgecolor="black")

    ax.set_title(f"Distribution of {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Frequency")

    return fig
def plot_boxplot(df, column):

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if column not in df.columns:
        raise ValueError(f"Column '{column}' does not exist.")

    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError("Box plot requires a numerical column.")

    values = df[column].dropna()

    if values.empty:
        raise ValueError("No valid numerical data available.")

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.boxplot(values)

    ax.set_title(f"Box Plot of {column}")
    ax.set_ylabel(column)

    return fig