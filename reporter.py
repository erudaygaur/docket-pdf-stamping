"""
reporter.py — Excel report generation for Docket PDF Stamping Utility
"""

import logging
import os
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side


# ── Colour palette ────────────────────────────────────────────────────────────
HDR_FILL   = PatternFill("solid", fgColor="1F4E79")   # dark blue header
TRUE_FILL  = PatternFill("solid", fgColor="C6EFCE")   # light green
FALSE_FILL = PatternFill("solid", fgColor="FFC7CE")   # light red
ALT_FILL   = PatternFill("solid", fgColor="DDEEFF")   # light blue alternate row

THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def _apply_header(ws, columns: list[str]) -> None:
    """Write and style the header row."""
    for col_idx, col_name in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font      = Font(bold=True, color="FFFFFF", size=12)
        cell.fill      = HDR_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = THIN_BORDER


def _apply_data_row(ws, row_idx: int, data: list, stamped: bool) -> None:
    """Write and style a data row."""
    for col_idx, value in enumerate(data, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = THIN_BORDER

        if col_idx == 2:  # Stamped column
            cell.fill = TRUE_FILL if stamped else FALSE_FILL
            cell.font = Font(bold=True, color="375623" if stamped else "9C0006")
        else:
            cell.fill = ALT_FILL if row_idx % 2 == 0 else PatternFill()


def generate_report(
    records: list[dict],
    report_path: str,
    logger: logging.Logger,
) -> bool:
    """
    Generate (or overwrite) an Excel report at *report_path*.

    Each record in *records* must have keys:
        file_name, stamped (bool), timestamp (str), remarks (str)

    Returns True on success, False on failure.
    """
    columns = ["File Name", "Stamped", "Timestamp", "Remarks"]

    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Stamping Report"

        # ── Row 1: merged title ───────────────────────────────────────────────
        ws.merge_cells("A1:D1")
        title_cell = ws["A1"]
        title_cell.value     = "Docket PDF Stamping — Processing Report"
        title_cell.font      = Font(bold=True, size=14, color="FFFFFF")
        title_cell.fill      = PatternFill("solid", fgColor="10375C")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30

        # ── Row 2: column headers ─────────────────────────────────────────────
        for col_idx, col_name in enumerate(columns, start=1):
            cell = ws.cell(row=2, column=col_idx, value=col_name)
            cell.font      = Font(bold=True, color="FFFFFF", size=11)
            cell.fill      = HDR_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border    = THIN_BORDER
        ws.row_dimensions[2].height = 20

        # Data rows starting at row 3
        for row_idx, rec in enumerate(records, start=3):
            stamped_bool = rec.get("stamped", False)
            data = [
                rec.get("file_name", ""),
                "TRUE" if stamped_bool else "FALSE",
                rec.get("timestamp", ""),
                rec.get("remarks", ""),
            ]
            _apply_data_row(ws, row_idx, data, stamped_bool)

        # Column widths
        ws.column_dimensions["A"].width = 35
        ws.column_dimensions["B"].width = 12
        ws.column_dimensions["C"].width = 22
        ws.column_dimensions["D"].width = 28

        # Freeze panes below header
        ws.freeze_panes = "A3"

        # Summary rows
        summary_row = len(records) + 4
        ws.cell(row=summary_row, column=1, value="Summary").font = Font(bold=True)
        ws.cell(row=summary_row + 1, column=1, value="Total Files")
        ws.cell(row=summary_row + 1, column=2, value=len(records))
        ws.cell(row=summary_row + 2, column=1, value="Successfully Stamped")
        ws.cell(row=summary_row + 2, column=2,
                value=sum(1 for r in records if r.get("stamped")))
        ws.cell(row=summary_row + 3, column=1, value="Failed")
        ws.cell(row=summary_row + 3, column=2,
                value=sum(1 for r in records if not r.get("stamped")))

        Path(report_path).parent.mkdir(parents=True, exist_ok=True)
        wb.save(report_path)
        logger.info("Excel report saved: %s", report_path)
        return True

    except PermissionError:
        logger.error("Permission denied writing Excel report: %s", report_path)
        return False
    except Exception as exc:
        logger.error("Excel write failure: %s", exc)
        return False
