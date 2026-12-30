from datetime import datetime
from io import BytesIO

import matplotlib.pyplot as plt
import streamlit as st

from src.bias_analysis.age_group_analysis import analyze_age_groups
from src.bias_analysis.demographic_analysis import (
    analyze_demographic_distribution,
    detect_demographic_columns,
)
from src.bias_analysis.missing_by_group import analyze_missing_by_group
from src.bias_analysis.quality_comparison import compare_data_quality_by_group
from src.data_loader.loader import load_csv
from src.data_quality.audit_pipeline import run_data_quality_audit
from src.dataset_overview.overview import (
    get_column_info,
    get_dataset_info,
    get_statistical_summary,
)
from src.eda.categorical_analysis import analyze_categorical_data
from src.eda.outlier_analysis import detect_outliers
from src.eda.visualization import plot_boxplot, plot_histogram
from src.reporting.report_generator import (
    DEFAULT_MAX_PDF_ROWS,
    generate_audit_report,
    generate_pdf_report,
)
from src.ui.styles import (
    ACCENT,
    apply_theme,
    render_kpi_card,
    render_page_header,
)

PAGES = [
    "Dashboard",
    "Data Upload",
    "Quality Audit",
    "EDA",
    "Demographic Analysis",
    "Reports",
    "Settings",
]

st.set_page_config(
    page_title="Healthcare Data Quality Auditor",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# SESSION STATE DEFAULTS
# ==========================================

if "theme" not in st.session_state:
    st.session_state["theme"] = "Light"
if "default_page" not in st.session_state:
    st.session_state["default_page"] = "Dashboard"
if "preview_rows" not in st.session_state:
    st.session_state["preview_rows"] = 10
if "current_page" not in st.session_state:
    st.session_state["current_page"] = st.session_state["default_page"]
if "audit_results" not in st.session_state:
    st.session_state["audit_results"] = None
if "uploaded_meta" not in st.session_state:
    st.session_state["uploaded_meta"] = None
if "uploaded_bytes" not in st.session_state:
    st.session_state["uploaded_bytes"] = None
if "selected_group_column" not in st.session_state:
    st.session_state["selected_group_column"] = None
if "audit_timestamp" not in st.session_state:
    st.session_state["audit_timestamp"] = None

apply_theme(st.session_state["theme"])


# ==========================================
# CACHED COMPUTATIONS
# ==========================================

@st.cache_data(show_spinner=False)
def _run_cached_audit(file_bytes: bytes, file_name: str) -> dict:
    buffer = BytesIO(file_bytes)
    buffer.name = file_name

    (
        df,
        missing_report,
        duplicate_report,
        invalid_report,
        inconsistent_report,
    ) = run_data_quality_audit(buffer)

    dataset_info = get_dataset_info(df)
    column_info = get_column_info(df)
    statistical_summary = get_statistical_summary(df)
    categorical_report = analyze_categorical_data(df)
    outlier_report = detect_outliers(df)
    demographic_columns = detect_demographic_columns(df)

    demographic_report = (
        analyze_demographic_distribution(df) if demographic_columns else None
    )
    age_group_report = (
        analyze_age_groups(df) if "age" in demographic_columns else None
    )

    return {
        "df": df,
        "missing_report": missing_report,
        "duplicate_report": duplicate_report,
        "invalid_report": invalid_report,
        "inconsistent_report": inconsistent_report,
        "dataset_info": dataset_info,
        "column_info": column_info,
        "statistical_summary": statistical_summary,
        "categorical_report": categorical_report,
        "outlier_report": outlier_report,
        "demographic_columns": demographic_columns,
        "demographic_report": demographic_report,
        "age_group_report": age_group_report,
    }


@st.cache_data(show_spinner=False)
def _build_csv_report(
    dataset_info,
    missing_report,
    duplicate_report,
    invalid_report,
    inconsistent_report,
    demographic_report,
    age_group_report,
    missing_group_report,
    quality_report,
):
    return generate_audit_report(
        dataset_info=dataset_info,
        missing_report=missing_report,
        duplicate_report=duplicate_report,
        invalid_report=invalid_report,
        inconsistent_report=inconsistent_report,
        demographic_report=demographic_report,
        age_group_report=age_group_report,
        missing_group_report=missing_group_report,
        quality_report=quality_report,
    )


@st.cache_data(show_spinner=False)
def _build_pdf_report(
    dataset_info,
    missing_report,
    duplicate_report,
    invalid_report,
    inconsistent_report,
    demographic_report,
    age_group_report,
    missing_group_report,
    quality_report,
):
    return generate_pdf_report(
        dataset_info=dataset_info,
        missing_report=missing_report,
        duplicate_report=duplicate_report,
        invalid_report=invalid_report,
        inconsistent_report=inconsistent_report,
        demographic_report=demographic_report,
        age_group_report=age_group_report,
        missing_group_report=missing_group_report,
        quality_report=quality_report,
        max_rows_per_section=DEFAULT_MAX_PDF_ROWS,
    )


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def _navigate(page_name: str) -> None:
    st.session_state["current_page"] = page_name
    st.rerun()


def _format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 ** 2:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 ** 2):.2f} MB"


def _plot_missing_bar(missing_report, top_n: int = 10):
    missing_only = (
        missing_report[missing_report["Missing Count"] > 0]
        .sort_values("Missing Percentage", ascending=True)
        .tail(top_n)
    )
    if missing_only.empty:
        return None

    fig, ax = plt.subplots(figsize=(7, max(2.8, len(missing_only) * 0.4)))
    ax.barh(missing_only["Column"], missing_only["Missing Percentage"], color=ACCENT)
    ax.set_xlabel("Missing Percentage (%)")
    ax.set_title("Top Columns with Missing Values")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    return fig


def _require_audit_results():
    results = st.session_state.get("audit_results")
    if results is None:
        st.info("No audit results available yet. Upload a dataset and run an audit first.")
        if st.button("Go to Data Upload", type="primary"):
            _navigate("Data Upload")
        return None
    return results


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:
    st.markdown("## Healthcare Data Quality Auditor")
    st.markdown(
        '<p class="sidebar-subtitle">Simple & Professional Analytics</p>',
        unsafe_allow_html=True,
    )

    current_idx = PAGES.index(st.session_state["current_page"])
    selected_page = st.radio(
        "Navigation",
        PAGES,
        index=current_idx,
        label_visibility="collapsed",
    )
    if selected_page != st.session_state["current_page"]:
        st.session_state["current_page"] = selected_page
        st.rerun()

    meta = st.session_state.get("uploaded_meta")
    results = st.session_state.get("audit_results")
    if meta and results:
        rows = f"{results['dataset_info']['Total Rows']:,}"
        st.markdown(
            f"""
            <div class="hq-sidebar-status">
                <strong>Active Dataset</strong>
                <small>{meta['name']}</small>
                <small>{rows} rows · Audited</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif meta:
        st.markdown(
            f"""
            <div class="hq-sidebar-status">
                <strong>Dataset Ready</strong>
                <small>{meta['name']}</small>
                <small>Pending audit</small>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="hq-sidebar-status">
                <strong>No Dataset Loaded</strong>
                <small>Upload a CSV on Data Upload</small>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==========================================
# PAGE: DASHBOARD HOME
# ==========================================

def render_dashboard():
    render_page_header(
        "Dashboard Overview",
        "Monitor dataset health, review key quality findings, and jump directly to analysis or reports.",
    )

    results = st.session_state.get("audit_results")
    meta = st.session_state.get("uploaded_meta")

    if results is None:
        st.markdown(
            '<span class="hq-status-badge">Status: Awaiting Dataset Upload</span>',
            unsafe_allow_html=True,
        )
        st.write("")

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card("Total Records", "—", "Upload a CSV to begin")
        with c2:
            render_kpi_card("Total Columns", "—", "Schema summary pending")
        with c3:
            render_kpi_card("Missing Values", "—", "Includes blanks & '?'")
        with c4:
            render_kpi_card("Invalid Findings", "—", "Rule-based checks")

        st.markdown("### Getting Started")
        left, right = st.columns([2, 1])
        with left:
            st.markdown(
                """
                <div class="hq-card">
                    <p style="margin:0 0 0.5rem 0;"><strong>Follow these 3 quick steps:</strong></p>
                    <ol style="margin:0; padding-left:1.2rem;">
                        <li>Open <strong>Data Upload</strong> and upload your healthcare CSV dataset.</li>
                        <li>Click <strong>Run Audit</strong> to analyze missing, duplicate, invalid, and inconsistent records.</li>
                        <li>Explore <strong>Quality Audit</strong>, <strong>EDA</strong>, <strong>Demographic Analysis</strong>, and download reports from <strong>Reports</strong>.</li>
                    </ol>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with right:
            st.write("")
            if st.button("Upload Dataset Now", type="primary", use_container_width=True):
                _navigate("Data Upload")
        return

    info = results["dataset_info"]
    missing_report = results["missing_report"]
    invalid_report = results["invalid_report"]
    inconsistent_report = results["inconsistent_report"]
    total_missing = int(missing_report["Missing Count"].sum())
    missing_cols = int(missing_report["Has Missing Values"].sum())
    missing_pct = (
        round((total_missing / info["Total Cells"]) * 100, 2)
        if info["Total Cells"] > 0 else 0.0
    )

    st.markdown(
        f'<span class="hq-status-badge">Dataset Loaded: {meta["name"]} · Audited {st.session_state["audit_timestamp"]}</span>',
        unsafe_allow_html=True,
    )
    st.write("")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Total Records", f"{info['Total Rows']:,}", f"Memory: {info['Memory Usage (MB)']} MB")
    with c2:
        render_kpi_card("Total Columns", f"{info['Total Columns']:,}", f"Duplicates: {info['Duplicate Records']:,}")
    with c3:
        render_kpi_card("Missing Values", f"{total_missing:,}", f"{missing_pct}% of cells ({missing_cols} cols)")
    with c4:
        render_kpi_card("Invalid Findings", f"{len(invalid_report):,}", f"Inconsistent: {len(inconsistent_report):,}")

    st.write("")
    chart_col, findings_col = st.columns([3, 2])

    with chart_col:
        st.subheader("Missing Values Overview")
        fig = _plot_missing_bar(missing_report, top_n=10)
        if fig is None:
            st.success("No missing values detected in this dataset.")
        else:
            try:
                st.pyplot(fig)
            finally:
                plt.close(fig)

    with findings_col:
        st.subheader("Key Audit Findings")
        st.markdown(
            f"""
            <div class="hq-card">
                <p style="margin:0.2rem 0;"><strong>Duplicate Rows:</strong> {info['Duplicate Records']:,}</p>
                <p style="margin:0.2rem 0;"><strong>Columns with Missing Data:</strong> {missing_cols} / {info['Total Columns']}</p>
                <p style="margin:0.2rem 0;"><strong>Invalid Values Flagged:</strong> {len(invalid_report):,}</p>
                <p style="margin:0.2rem 0;"><strong>Inconsistent Text Values:</strong> {len(inconsistent_report):,}</p>
                <p style="margin:0.2rem 0;"><strong>Potential Outliers:</strong> {len(results['outlier_report']):,}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Quick Navigation")
        q1, q2 = st.columns(2)
        with q1:
            if st.button("Quality Audit", use_container_width=True):
                _navigate("Quality Audit")
            if st.button("Demographic Analysis", use_container_width=True):
                _navigate("Demographic Analysis")
        with q2:
            if st.button("Exploratory Analysis", use_container_width=True):
                _navigate("EDA")
            if st.button("Download Reports", use_container_width=True):
                _navigate("Reports")


# ==========================================
# PAGE: DATA UPLOAD
# ==========================================

def render_data_upload():
    render_page_header(
        "Data Upload",
        "Upload a healthcare CSV dataset, preview its contents, and run the quality audit.",
    )

    uploaded_file = st.file_uploader(
        "Upload your healthcare CSV file",
        type=["csv"],
        help="Currently supports CSV files.",
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        st.session_state["uploaded_bytes"] = file_bytes
        st.session_state["uploaded_meta"] = {
            "name": uploaded_file.name,
            "size": len(file_bytes),
        }

    file_bytes = st.session_state.get("uploaded_bytes")
    meta = st.session_state.get("uploaded_meta")

    if not file_bytes or not meta:
        st.info("Select a CSV file above to preview it and run the audit.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card("File Name", meta["name"])
    with c2:
        render_kpi_card("File Size", _format_size(meta["size"]))

    try:
        preview_buf = BytesIO(file_bytes)
        preview_buf.name = meta["name"]
        preview_df = load_csv(preview_buf)
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
        return

    with c3:
        render_kpi_card("Shape", f"{preview_df.shape[0]:,} × {preview_df.shape[1]}")

    st.subheader("Dataset Preview")
    st.dataframe(
        preview_df.head(st.session_state["preview_rows"]),
        use_container_width=True,
    )

    if st.button("Run Audit", type="primary"):
        progress_bar = st.progress(0)
        status_text = st.empty()
        try:
            status_text.info("Loading and auditing dataset — 25%")
            progress_bar.progress(25)
            results = _run_cached_audit(file_bytes, meta["name"])
            progress_bar.progress(100)
            status_text.success("Audit completed successfully! — 100%")

            st.session_state["audit_results"] = results
            st.session_state["audit_timestamp"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
            st.success("Dataset audit is ready. Use the sidebar or button below to view results.")
            if st.button("Open Dashboard"):
                _navigate("Dashboard")
        except (FileNotFoundError, ValueError) as exc:
            progress_bar.empty()
            status_text.empty()
            st.error(str(exc))
        except Exception as exc:
            progress_bar.empty()
            status_text.empty()
            st.error("An unexpected error occurred while running the audit.")
            st.exception(exc)


# ==========================================
# PAGE: QUALITY AUDIT
# ==========================================

def render_quality_audit():
    render_page_header(
        "Data Quality Audit",
        "Inspect missing values, duplicate records, invalid entries, and inconsistent formatting.",
    )
    results = _require_audit_results()
    if results is None:
        return

    missing_report = results["missing_report"]
    duplicate_report = results["duplicate_report"]
    invalid_report = results["invalid_report"]
    inconsistent_report = results["inconsistent_report"]
    column_info = results["column_info"]

    st.subheader("Column Information")
    st.dataframe(column_info, use_container_width=True)

    st.subheader("Missing Values Analysis")
    total_missing = int(missing_report["Missing Count"].sum())
    st.metric("Total Missing Cells", f"{total_missing:,}")
    st.caption("Includes NaN/null values, blank or whitespace-only strings, and '?' placeholders.")
    fig = _plot_missing_bar(missing_report, top_n=12)
    if fig is not None:
        try:
            st.pyplot(fig)
        finally:
            plt.close(fig)
    st.dataframe(missing_report, use_container_width=True)

    st.subheader("Duplicate Records Analysis")
    st.dataframe(duplicate_report, use_container_width=True)

    st.subheader("Invalid Values Analysis")
    st.metric("Total Invalid Findings", f"{len(invalid_report):,}")
    st.dataframe(invalid_report, use_container_width=True)

    st.subheader("Inconsistent Values Analysis")
    st.metric("Total Inconsistent Findings", f"{len(inconsistent_report):,}")
    st.dataframe(inconsistent_report, use_container_width=True)


# ==========================================
# PAGE: EDA
# ==========================================

def render_eda():
    render_page_header(
        "Exploratory Data Analysis",
        "Explore categorical frequencies, numerical statistics, potential outliers, and distributions.",
    )
    results = _require_audit_results()
    if results is None:
        return

    df = results["df"]
    statistical_summary = results["statistical_summary"]
    categorical_report = results["categorical_report"]
    outlier_report = results["outlier_report"]

    st.subheader("Numerical Statistical Summary")
    if statistical_summary.empty:
        st.info("No numerical columns available for statistical analysis.")
    else:
        st.dataframe(statistical_summary, use_container_width=True)

    st.subheader("Categorical Analysis")
    if categorical_report.empty:
        st.info("No categorical columns available.")
    else:
        st.dataframe(categorical_report, use_container_width=True)

    st.subheader("Potential Outlier Analysis")
    if outlier_report.empty:
        st.info("No potential outliers detected.")
    else:
        st.dataframe(outlier_report, use_container_width=True)

    st.subheader("Data Visualization")
    numerical_columns = df.select_dtypes(include="number").columns.tolist()
    if numerical_columns:
        selected_column = st.selectbox("Select a numerical column", numerical_columns)

        c1, c2 = st.columns(2)
        with c1:
            st.write("Histogram")
            histogram_fig = plot_histogram(df, selected_column)
            try:
                st.pyplot(histogram_fig)
            finally:
                plt.close(histogram_fig)

        with c2:
            st.write("Box Plot")
            boxplot_fig = plot_boxplot(df, selected_column)
            try:
                st.pyplot(boxplot_fig)
            finally:
                plt.close(boxplot_fig)
    else:
        st.info("No numerical columns available for visualization.")


# ==========================================
# PAGE: DEMOGRAPHIC ANALYSIS
# ==========================================

def render_demographic_analysis():
    render_page_header(
        "Demographic Analysis",
        "Review demographic distributions and compare data quality patterns across groups.",
    )
    results = _require_audit_results()
    if results is None:
        return

    df = results["df"]
    invalid_report = results["invalid_report"]
    demographic_columns = results["demographic_columns"]
    demographic_report = results["demographic_report"]
    age_group_report = results["age_group_report"]

    if not demographic_columns:
        st.info("No demographic columns detected in this dataset.")
        return

    st.subheader("Demographic Distribution")
    if demographic_report is None or demographic_report.empty:
        st.info("No demographic distribution available.")
    else:
        st.dataframe(demographic_report, use_container_width=True)

    st.subheader("Age Group Distribution")
    if age_group_report is None or age_group_report.empty:
        st.info("Age column not available or contains no recognizable age values.")
    else:
        st.dataframe(age_group_report, use_container_width=True)

    st.subheader("Missing Values by Group")
    grouping_columns = [
        demographic_columns[key]
        for key in ("gender", "race")
        if key in demographic_columns
    ]

    if not grouping_columns:
        st.info(
            "No categorical demographic columns available for group-wise missing value analysis."
        )
        return

    selected_group_column = st.selectbox(
        "Select a demographic group",
        grouping_columns,
    )
    st.session_state["selected_group_column"] = selected_group_column

    missing_group_report = analyze_missing_by_group(df, selected_group_column)
    if missing_group_report.empty:
        st.success("No missing values found in the selected groups.")
    else:
        st.dataframe(missing_group_report, use_container_width=True)

    st.subheader("Data Quality Comparison")
    quality_report = compare_data_quality_by_group(
        df, selected_group_column, invalid_report
    )
    st.dataframe(quality_report, use_container_width=True)
    st.caption(
        "Group differences indicate data quality patterns; they do not prove discrimination."
    )


# ==========================================
# PAGE: REPORTS
# ==========================================

def render_reports():
    render_page_header(
        "Reports & Downloads",
        "Export detailed CSV and summary PDF audit reports for your dataset.",
    )
    results = _require_audit_results()
    if results is None:
        return

    df = results["df"]
    demographic_columns = results["demographic_columns"]
    grouping_columns = [
        demographic_columns[key]
        for key in ("gender", "race")
        if key in demographic_columns
    ]

    selected_group = st.session_state.get("selected_group_column")
    if selected_group not in grouping_columns:
        selected_group = grouping_columns[0] if grouping_columns else None

    missing_group_report = (
        analyze_missing_by_group(df, selected_group) if selected_group else None
    )
    quality_report = (
        compare_data_quality_by_group(df, selected_group, results["invalid_report"])
        if selected_group else None
    )

    st.markdown(
        f"""
        <div class="hq-card">
            <strong>Last Audit Run:</strong> {st.session_state.get('audit_timestamp', '—')}<br>
            <strong>Dataset:</strong> {st.session_state['uploaded_meta']['name']}<br>
            <strong>Demographic Grouping Included:</strong> {selected_group or 'None'}
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("CSV Detailed Report")
        st.write("Contains complete audit tables across all available sections.")
        audit_csv = _build_csv_report(
            dataset_info=results["dataset_info"],
            missing_report=results["missing_report"],
            duplicate_report=results["duplicate_report"],
            invalid_report=results["invalid_report"],
            inconsistent_report=results["inconsistent_report"],
            demographic_report=results["demographic_report"],
            age_group_report=results["age_group_report"],
            missing_group_report=missing_group_report,
            quality_report=quality_report,
        )
        st.download_button(
            label="Download CSV Audit Report",
            data=audit_csv,
            file_name="healthcare_data_quality_audit.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col2:
        st.subheader("PDF Summary Report")
        st.write(
            f"Formatted summary report (up to {DEFAULT_MAX_PDF_ROWS} rows per section for fast generation)."
        )
        pdf_data = _build_pdf_report(
            dataset_info=results["dataset_info"],
            missing_report=results["missing_report"],
            duplicate_report=results["duplicate_report"],
            invalid_report=results["invalid_report"],
            inconsistent_report=results["inconsistent_report"],
            demographic_report=results["demographic_report"],
            age_group_report=results["age_group_report"],
            missing_group_report=missing_group_report,
            quality_report=quality_report,
        )
        st.download_button(
            label="Download PDF Audit Report",
            data=pdf_data,
            file_name="healthcare_data_quality_audit.pdf",
            mime="application/pdf",
            use_container_width=True,
        )


# ==========================================
# PAGE: SETTINGS
# ==========================================

def render_settings():
    render_page_header(
        "Settings",
        "Customize theme and display preferences for this session.",
    )

    with st.container():
        theme = st.selectbox(
            "Theme",
            ["Light", "Dark", "System"],
            index=["Light", "Dark", "System"].index(st.session_state["theme"]),
        )
        default_page = st.selectbox(
            "Default landing page",
            PAGES,
            index=PAGES.index(st.session_state["default_page"]),
        )
        preview_rows = st.slider(
            "Preview rows per page (Data Upload)",
            min_value=5,
            max_value=100,
            value=st.session_state["preview_rows"],
            step=5,
        )

        if st.button("Apply Settings", type="primary"):
            st.session_state["theme"] = theme
            st.session_state["default_page"] = default_page
            st.session_state["preview_rows"] = preview_rows
            st.success("Preferences updated.")
            st.rerun()


# ==========================================
# ROUTE ACTIVE PAGE
# ==========================================

page_routes = {
    "Dashboard": render_dashboard,
    "Data Upload": render_data_upload,
    "Quality Audit": render_quality_audit,
    "EDA": render_eda,
    "Demographic Analysis": render_demographic_analysis,
    "Reports": render_reports,
    "Settings": render_settings,
}

page_routes[st.session_state["current_page"]]()
