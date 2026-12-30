# Healthcare Data Quality Auditor

A Streamlit application for auditing healthcare CSV datasets, performing exploratory data analysis, checking demographic representation and data quality disparities, and exporting CSV/PDF audit reports.


## 🚀 Live Demo

Try the application here:

[Healthcare Data Quality Auditor](https://healthcare-data-quality-auditor-iphnmkpjtsncef2hkcsg36.streamlit.app/)




## Features

- **Data Quality Audit:** Missing values (including blank/whitespace strings and `?` placeholders), duplicate records, invalid values, and inconsistent text formatting.
- **Dataset Overview & EDA:** Row/column metrics, schema summary, numerical statistics, categorical distributions, IQR-based outlier detection, histograms, and box plots.
- **Demographic Bias Analysis:** Automatic detection of demographic columns (`gender`/`sex`, `age`/`age_group`, `race`/`ethnicity`), age group distributions (supports both numeric ages and bracketed intervals like `[0-10)`), and group-wise missing/invalid value comparisons.
- **Reporting:** Downloadable CSV and PDF audit reports (large tables in PDF are capped for performance).

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
streamlit run app.py
```

## Project Structure

```text
app.py
requirements.txt
src/
  data_loader/       # CSV loading and validation
  data_quality/      # Missing, duplicate, invalid, and inconsistent checks
  dataset_overview/  # Dataset metrics and column metadata
  eda/               # Categorical, numerical, outlier, and chart modules
  bias_analysis/     # Demographic distributions and group comparisons
  reporting/         # CSV and PDF report generation
data/
  raw/               # Input datasets (ignored by git)
  processed/         # Processed outputs
reports/             # Generated reports
tests/               # Automated tests
```
