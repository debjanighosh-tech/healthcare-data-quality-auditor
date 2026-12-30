from datetime import datetime
from html import escape
from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


DEFAULT_MAX_PDF_ROWS = 200


def _collect_sections(
    missing_report,
    duplicate_report,
    invalid_report,
    inconsistent_report,
    demographic_report=None,
    age_group_report=None,
    missing_group_report=None,
    quality_report=None,
):
    required_reports = {
        "Missing Values": missing_report,
        "Duplicate Records": duplicate_report,
        "Invalid Values": invalid_report,
        "Inconsistent Values": inconsistent_report,
    }
    optional_reports = {
        "Demographic Distribution": demographic_report,
        "Age Group Distribution": age_group_report,
        "Missing Values by Group": missing_group_report,
        "Data Quality Comparison": quality_report,
    }
    return required_reports, optional_reports


def generate_audit_report(
    dataset_info,
    missing_report,
    duplicate_report,
    invalid_report,
    inconsistent_report,
    demographic_report=None,
    age_group_report=None,
    missing_group_report=None,
    quality_report=None,
):
    """Build a downloadable UTF-8 CSV audit report across all available sections."""
    if not isinstance(dataset_info, dict):
        raise TypeError("Dataset information must be a dictionary.")

    required_reports, optional_reports = _collect_sections(
        missing_report,
        duplicate_report,
        invalid_report,
        inconsistent_report,
        demographic_report,
        age_group_report,
        missing_group_report,
        quality_report,
    )

    sections = []

    overview_df = pd.DataFrame([
        {"Metric": key, "Value": value}
        for key, value in dataset_info.items()
    ])
    overview_df.insert(0, "Report Section", "Dataset Overview")
    sections.append(overview_df)

    for section_name, report in required_reports.items():
        if not isinstance(report, pd.DataFrame):
            raise TypeError(f"{section_name} must be a pandas DataFrame.")

        if report.empty:
            sections.append(pd.DataFrame([{
                "Report Section": section_name,
                "Result": "No findings",
            }]))
        else:
            section_df = report.copy()
            section_df.insert(0, "Report Section", section_name)
            sections.append(section_df)

    for section_name, report in optional_reports.items():
        if report is None:
            continue

        if not isinstance(report, pd.DataFrame):
            raise TypeError(f"{section_name} must be a pandas DataFrame.")

        if report.empty:
            sections.append(pd.DataFrame([{
                "Report Section": section_name,
                "Result": "No findings",
            }]))
        else:
            section_df = report.copy()
            section_df.insert(0, "Report Section", section_name)
            sections.append(section_df)

    combined_report = pd.concat(sections, ignore_index=True, sort=False)
    return combined_report.to_csv(index=False).encode("utf-8-sig")


def generate_pdf_report(
    dataset_info,
    missing_report,
    duplicate_report,
    invalid_report,
    inconsistent_report,
    demographic_report=None,
    age_group_report=None,
    missing_group_report=None,
    quality_report=None,
    max_rows_per_section=DEFAULT_MAX_PDF_ROWS,
):
    """Build a downloadable PDF audit report, capping large tables for performance."""
    if not isinstance(dataset_info, dict):
        raise TypeError("Dataset information must be a dictionary.")

    if max_rows_per_section is not None and max_rows_per_section < 1:
        raise ValueError("max_rows_per_section must be a positive integer or None.")

    required_reports, optional_reports = _collect_sections(
        missing_report,
        duplicate_report,
        invalid_report,
        inconsistent_report,
        demographic_report,
        age_group_report,
        missing_group_report,
        quality_report,
    )

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="Healthcare Data Quality Audit Report",
        author="Healthcare Data Quality Auditor",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#183B56"),
        spaceAfter=8,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#526777"),
        spaceAfter=5,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#183B56"),
        spaceBefore=15,
        spaceAfter=8,
    )
    cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontSize=7.5,
        leading=10,
        wordWrap="CJK",
    )
    note_style = ParagraphStyle(
        "TableNote",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#526777"),
        spaceBefore=4,
    )
    header_style = ParagraphStyle(
        "TableHeader",
        parent=cell_style,
        textColor=colors.white,
        fontName="Helvetica-Bold",
    )

    def format_value(value):
        if value is None:
            return "-"
        try:
            if pd.isna(value):
                return "-"
        except (TypeError, ValueError):
            pass
        return str(value).replace("\n", " ")

    def create_table(headers, rows):
        number_of_columns = len(headers)
        font_size = 7.5 if number_of_columns <= 6 else 6.5

        table_cell = ParagraphStyle(
            "DynamicCell",
            parent=cell_style,
            fontSize=font_size,
        )
        table_header = ParagraphStyle(
            "DynamicHeader",
            parent=header_style,
            fontSize=font_size,
        )

        table_data = [[
            Paragraph(escape(str(header)), table_header)
            for header in headers
        ]]

        for row in rows:
            table_data.append([
                Paragraph(escape(format_value(value)), table_cell)
                for value in row
            ])

        column_width = doc.width / number_of_columns
        pdf_table = Table(
            table_data,
            colWidths=[column_width] * number_of_columns,
            repeatRows=1,
            hAlign="LEFT",
        )
        pdf_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#183B56")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F8"),
            ]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DEE5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        return pdf_table

    story = [
        Paragraph("Healthcare Data Quality Auditor", title_style),
        Paragraph("DATA QUALITY AUDIT REPORT", subtitle_style),
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            subtitle_style,
        ),
        Spacer(1, 12),
        Paragraph("1. Dataset Overview", section_style),
        create_table(
            ["Metric", "Value"],
            [[key, value] for key, value in dataset_info.items()],
        ),
        Spacer(1, 12),
    ]

    def add_report_section(section_name, report):
        if not isinstance(report, pd.DataFrame):
            raise TypeError(f"{section_name} must be a pandas DataFrame.")

        story.append(Paragraph(escape(section_name), section_style))

        if report.empty:
            story.append(Paragraph("No findings detected.", cell_style))
        else:
            total_rows = len(report)
            truncated = (
                max_rows_per_section is not None
                and total_rows > max_rows_per_section
            )
            display_df = report.head(max_rows_per_section) if truncated else report
            story.append(create_table(display_df.columns.tolist(), display_df.values.tolist()))
            if truncated:
                story.append(Paragraph(
                    f"Showing first {max_rows_per_section} of {total_rows:,} rows. "
                    "Download the CSV report for full data.",
                    note_style,
                ))

        story.append(Spacer(1, 10))

    section_number = 2

    for name, report in required_reports.items():
        add_report_section(f"{section_number}. {name}", report)
        section_number += 1

    for name, report in optional_reports.items():
        if report is None:
            continue
        add_report_section(f"{section_number}. {name}", report)
        section_number += 1

    def add_footer(canvas, document):
        canvas.saveState()
        page_width, _ = landscape(A4)
        canvas.setStrokeColor(colors.HexColor("#D5DEE5"))
        canvas.line(15 * mm, 13 * mm, page_width - 15 * mm, 13 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#526777"))
        canvas.drawString(15 * mm, 8 * mm, "Healthcare Data Quality Auditor")
        canvas.drawRightString(page_width - 15 * mm, 8 * mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    buffer.seek(0)
    return buffer.getvalue()
