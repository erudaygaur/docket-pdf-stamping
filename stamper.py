"""
stamper.py — Core PDF stamping logic for Docket PDF Stamping Utility
"""

import io
import logging
import os
import tempfile
from pathlib import Path

from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas as rl_canvas


def _image_stamp_to_pdf_bytes(stamp_path: str, page_width: float, page_height: float) -> bytes:
    """
    Convert a PNG/JPG stamp into a single-page PDF overlay sized to the target page.
    The stamp is placed in the bottom-right corner with a small margin.
    Returns raw PDF bytes.
    """
    img = Image.open(stamp_path).convert("RGBA")

    # Target stamp size: ~22% of page width, maintain aspect ratio
    max_stamp_w = page_width * 0.22
    aspect = img.height / img.width
    stamp_w = max_stamp_w
    stamp_h = stamp_w * aspect

    # Bottom-right placement with 20pt margin
    margin = 20
    x = page_width - stamp_w - margin
    y = margin  # reportlab y=0 is bottom-left

    # Build a transparent overlay PDF in memory
    buf = io.BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=(page_width, page_height))

    # Save image to a temp file so reportlab can read it
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        # Flatten transparency onto white background for JPEG-based PDFs,
        # but keep PNG for proper transparency support
        tmp_path = tmp.name
        img.save(tmp_path, format="PNG")

    try:
        c.drawImage(tmp_path, x, y, width=stamp_w, height=stamp_h, mask="auto")
    finally:
        os.unlink(tmp_path)

    c.save()
    buf.seek(0)
    return buf.read()


def stamp_pdf(
    input_path: str,
    stamp_path: str,
    output_path: str,
    logger: logging.Logger,
) -> tuple[bool, str]:
    """
    Apply stamp to the last page of *input_path* and write to *output_path*.

    Returns (success: bool, remark: str).
    """
    stamp_ext = Path(stamp_path).suffix.lower()

    # ── Validate input PDF ───────────────────────────────────────────────────
    try:
        reader = PdfReader(input_path)
    except FileNotFoundError:
        logger.error("File not found: %s", input_path)
        return False, "File not found"
    except PermissionError:
        logger.error("Permission denied: %s", input_path)
        return False, "Permission denied"
    except Exception as exc:
        logger.error("Cannot open PDF '%s': %s", input_path, exc)
        return False, "Corrupted PDF"

    # ── Check for encryption ─────────────────────────────────────────────────
    if reader.is_encrypted:
        logger.warning("Encrypted PDF skipped: %s", input_path)
        return False, "Encrypted PDF"

    # ── Check page count ─────────────────────────────────────────────────────
    num_pages = len(reader.pages)
    if num_pages == 0:
        logger.warning("Empty PDF (0 pages): %s", input_path)
        return False, "Empty PDF"

    logger.info("Processing '%s'  (%d page(s))", Path(input_path).name, num_pages)

    # ── Get last page dimensions ─────────────────────────────────────────────
    last_page = reader.pages[num_pages - 1]
    page_w = float(last_page.mediabox.width)
    page_h = float(last_page.mediabox.height)

    # ── Build stamp overlay PDF ──────────────────────────────────────────────
    try:
        if stamp_ext in {".png", ".jpg", ".jpeg"}:
            stamp_pdf_bytes = _image_stamp_to_pdf_bytes(stamp_path, page_w, page_h)
        elif stamp_ext == ".pdf":
            with open(stamp_path, "rb") as f:
                stamp_pdf_bytes = f.read()
        else:
            return False, "Unsupported format"

        stamp_reader = PdfReader(io.BytesIO(stamp_pdf_bytes))
        stamp_page = stamp_reader.pages[0]
    except Exception as exc:
        logger.error("Failed to prepare stamp: %s", exc)
        return False, "Corrupted stamp"

    # ── Merge stamp onto last page ───────────────────────────────────────────
    try:
        writer = PdfWriter()

        for i, page in enumerate(reader.pages):
            if i == num_pages - 1:
                page.merge_page(stamp_page)
            writer.add_page(page)

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as out_file:
            writer.write(out_file)

    except PermissionError:
        logger.error("Permission denied writing output: %s", output_path)
        return False, "Permission denied"
    except Exception as exc:
        logger.error("Failed to write stamped PDF '%s': %s", output_path, exc)
        return False, f"Runtime error: {exc}"

    logger.info("Stamped → %s", Path(output_path).name)
    return True, "Success"
