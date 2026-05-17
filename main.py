"""
main.py — Docket PDF Stamping Utility
======================================
Reads PDF files from `input_pdfs/`, applies a stamp to the last page
of each, saves stamped files into `Stamped Docs/`, and produces an
Excel report at `reports/stamping_report.xlsx`.

Run directly:
    python main.py

Build executable:
    pyinstaller --onefile --console main.py
"""

import os
import sys
import time
from pathlib import Path

from utils import (
    setup_logging,
    collect_pdf_files,
    validate_stamp,
    ensure_output_folder,
    stamped_filename,
    now_str,
)
from stamper import stamp_pdf
from reporter import generate_report


# ── Configuration ─────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent.resolve()
INPUT_DIR   = BASE_DIR / "input_pdfs"
STAMP_PATH  = BASE_DIR / "stamps" / "StampTNH.png"   # change if using JPG/PDF
OUTPUT_DIR  = BASE_DIR / "Stamped Docs"
REPORT_PATH = BASE_DIR / "reports" / "stamping_report.xlsx"
LOG_DIR     = BASE_DIR / "logs"


def print_banner() -> None:
    print("=" * 60)
    print("       DOCKET PDF STAMPING UTILITY  —  TNH Solutions")
    print("=" * 60)
    print()


def print_summary(total: int, success: int, failed: int, elapsed: float) -> None:
    print()
    print("=" * 60)
    print("                   EXECUTION SUMMARY")
    print("=" * 60)
    print(f"  Total files found      : {total}")
    print(f"  Successfully stamped   : {success}")
    print(f"  Failed                 : {failed}")
    print(f"  Time elapsed           : {elapsed:.2f} seconds")
    print(f"  Report saved to        : {REPORT_PATH}")
    print("=" * 60)
    print()
    print("  Press ENTER to exit...")


def main() -> None:
    print_banner()
    start_time = time.time()

    logger = setup_logging(str(LOG_DIR))
    logger.info("Docket PDF Stamping Utility started")
    logger.info("Base directory : %s", BASE_DIR)
    logger.info("Input folder   : %s", INPUT_DIR)
    logger.info("Stamp file     : %s", STAMP_PATH)
    logger.info("Output folder  : %s", OUTPUT_DIR)

    # ── 1. Validate stamp ────────────────────────────────────────────────────
    stamp_ok, stamp_msg = validate_stamp(str(STAMP_PATH), logger)
    if not stamp_ok:
        logger.critical("Stamp validation failed (%s). Aborting.", stamp_msg)
        print(f"\n  ERROR: {stamp_msg}. Please check the stamps/ folder.\n")
        input("  Press ENTER to exit...")
        sys.exit(1)

    # ── 2. Collect input PDFs ────────────────────────────────────────────────
    pdf_files = collect_pdf_files(str(INPUT_DIR), logger)
    if not pdf_files:
        logger.warning("No PDF files found in input folder. Exiting.")
        print("\n  No PDF files found in input_pdfs/ folder.\n")
        input("  Press ENTER to exit...")
        sys.exit(0)

    # ── 3. Prepare output folder ─────────────────────────────────────────────
    out_folder = ensure_output_folder(str(BASE_DIR), logger)

    # ── 4. Process each PDF ──────────────────────────────────────────────────
    records: list[dict] = []
    success_count = 0
    failed_count  = 0

    for pdf_path in pdf_files:
        logger.info("─" * 50)
        logger.info("Processing: %s", pdf_path.name)
        ts = now_str()

        out_name = stamped_filename(pdf_path)
        out_path = out_folder / out_name

        ok, remark = stamp_pdf(
            input_path=str(pdf_path),
            stamp_path=str(STAMP_PATH),
            output_path=str(out_path),
            logger=logger,
        )

        records.append({
            "file_name" : pdf_path.name,
            "stamped"   : ok,
            "timestamp" : ts,
            "remarks"   : remark,
        })

        if ok:
            success_count += 1
            logger.info("✔ SUCCESS  →  %s", out_path)
        else:
            failed_count += 1
            logger.warning("✘ FAILED   →  %s  (reason: %s)", pdf_path.name, remark)

    # ── 5. Generate Excel report ─────────────────────────────────────────────
    logger.info("─" * 50)
    logger.info("Generating Excel report...")
    report_ok = generate_report(records, str(REPORT_PATH), logger)
    if not report_ok:
        logger.error("Excel report could not be saved.")

    # ── 6. Final summary ──────────────────────────────────────────────────────
    elapsed = time.time() - start_time
    logger.info("=" * 50)
    logger.info("SUMMARY  |  Total: %d  |  OK: %d  |  Failed: %d",
                len(pdf_files), success_count, failed_count)
    logger.info("Elapsed: %.2f seconds", elapsed)
    logger.info("=" * 50)

    print_summary(len(pdf_files), success_count, failed_count, elapsed)

    # Keep CMD window open (relevant when running as .exe)
    try:
        input()
    except EOFError:
        pass


if __name__ == "__main__":
    main()
