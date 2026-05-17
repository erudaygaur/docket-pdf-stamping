"""
utils.py — Helper utilities for Docket PDF Stamping Utility
"""

import os
import logging
from pathlib import Path
from datetime import datetime

# ── Supported stamp formats ──────────────────────────────────────────────────
SUPPORTED_STAMP_FORMATS = {".png", ".jpg", ".jpeg", ".pdf"}


def setup_logging(log_dir: str = "logs") -> logging.Logger:
    """Configure and return a logger that writes to both console and file."""
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, "app.log")

    logger = logging.getLogger("DocketStamper")
    logger.setLevel(logging.DEBUG)

    fmt = logging.Formatter(
        "%(asctime)s  [%(levelname)-8s]  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)

    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)

    return logger


def collect_pdf_files(folder: str, logger: logging.Logger) -> list[Path]:
    """Return a list of PDF Paths found in *folder*. Logs non-PDF files skipped."""
    folder_path = Path(folder)
    if not folder_path.exists():
        logger.error("Input folder does not exist: %s", folder)
        return []

    pdfs = []
    for entry in sorted(folder_path.iterdir()):
        if not entry.is_file():
            continue
        if entry.suffix.lower() == ".pdf":
            pdfs.append(entry)
            logger.debug("Found PDF: %s", entry.name)
        else:
            logger.warning("Skipping non-PDF file: %s", entry.name)

    logger.info("Total PDF files found: %d", len(pdfs))
    return pdfs


def validate_stamp(stamp_path: str, logger: logging.Logger) -> tuple[bool, str]:
    """
    Validate the stamp file.
    Returns (is_valid: bool, reason: str).
    """
    path = Path(stamp_path)

    if not path.exists():
        msg = f"Stamp file not found: {stamp_path}"
        logger.error(msg)
        return False, "Stamp missing"

    if not path.is_file():
        msg = f"Stamp path is not a file: {stamp_path}"
        logger.error(msg)
        return False, "Stamp missing"

    if path.suffix.lower() not in SUPPORTED_STAMP_FORMATS:
        msg = f"Unsupported stamp format '{path.suffix}': {stamp_path}"
        logger.error(msg)
        return False, "Unsupported format"

    try:
        with open(stamp_path, "rb") as f:
            _ = f.read(16)  # just check readability
    except PermissionError:
        logger.error("Permission denied reading stamp: %s", stamp_path)
        return False, "Permission denied"
    except OSError as exc:
        logger.error("Cannot read stamp (%s): %s", exc, stamp_path)
        return False, "Corrupted stamp"

    logger.info("Stamp validated: %s", path.name)
    return True, "OK"


def ensure_output_folder(base_dir: str, logger: logging.Logger) -> Path:
    """Create and return the 'Stamped Docs' output folder."""
    out = Path(base_dir) / "Stamped Docs"
    out.mkdir(parents=True, exist_ok=True)
    logger.debug("Output folder ready: %s", out)
    return out


def stamped_filename(original: Path) -> str:
    """Return 'originalname_stamped.pdf' for a given Path."""
    return f"{original.stem}_stamped.pdf"


def now_str() -> str:
    """Return current timestamp as a readable string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
