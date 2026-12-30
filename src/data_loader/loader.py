from pathlib import Path
import pandas as pd


def load_csv(file_source):
    """Load and validate a CSV from a file path or readable file-like object."""

    # Identify input type
    if isinstance(file_source, (str, Path)):
        path = Path(file_source)

        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found: {path}")

        if not path.is_file():
            raise ValueError(f"The given path is not a file: {path}")

        if path.suffix.lower() != ".csv":
            raise ValueError(f"Only CSV files are supported: {path.suffix}")

        source = path

    elif hasattr(file_source, "read"):
        filename = getattr(file_source, "name", None)

        if isinstance(filename, str) and filename and not filename.lower().endswith(".csv"):
            raise ValueError("Only CSV files are supported.")

        source = file_source

        # Reset file pointer before reading
        if hasattr(source, "seek"):
            source.seek(0)

    else:
        raise TypeError("Input must be a file path or a readable uploaded file.")

    # Read CSV and handle errors
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        raise ValueError("The CSV file is empty.")
    except pd.errors.ParserError:
        raise ValueError("The CSV file format is invalid.")
    except UnicodeDecodeError:
        raise ValueError("Unable to read the file encoding.")

    # Ensure dataset has rows
    if df.empty:
        raise ValueError("The CSV file contains no data rows.")

    return df
