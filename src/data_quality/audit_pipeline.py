
from src.data_loader.loader import load_csv

from src.data_quality.missing_values import analyze_missing_values
from src.data_quality.duplicate_records import analyze_duplicate_records
from src.data_quality.invalid_values import analyze_invalid_values
from src.data_quality.inconsistent_values import analyze_inconsistent_values


def run_data_quality_audit(file_source, progress_callback=None):

    # Step 1: Load CSV
    df = load_csv(file_source)

    if progress_callback:
        progress_callback(10, "CSV loaded successfully")

    # Step 2: Missing Values Analysis
    missing_report = analyze_missing_values(df)

    if progress_callback:
        progress_callback(30, "Missing values analysis completed")

    # Step 3: Duplicate Records Analysis
    duplicate_report = analyze_duplicate_records(df)

    if progress_callback:
        progress_callback(50, "Duplicate records analysis completed")

    # Step 4: Invalid Values Analysis
    invalid_report = analyze_invalid_values(df)

    if progress_callback:
        progress_callback(70, "Invalid values analysis completed")

    # Step 5: Inconsistent Values Analysis
    inconsistent_report = analyze_inconsistent_values(df)

    if progress_callback:
        progress_callback(90, "Inconsistent values analysis completed")

    # Return all reports
    return (
        df,
        missing_report,
        duplicate_report,
        invalid_report,
        inconsistent_report
    )
