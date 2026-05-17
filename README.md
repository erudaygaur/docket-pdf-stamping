# Docket PDF Stamping Utility

A Python utility that automatically stamps the **last page** of every PDF in a folder, saves stamped copies, and produces an Excel report.

---

## Project Structure

```
docket_project/
│
├── input_pdfs/          ← Place your PDFs here
├── stamps/
│   └── StampTNH.png     ← Stamp image (PNG / JPG / PDF)
├── Stamped Docs/        ← Auto-created; stamped PDFs saved here
├── reports/
│   └── stamping_report.xlsx
├── logs/
│   └── app.log
│
├── main.py              ← Entry point
├── stamper.py           ← PDF stamping logic
├── reporter.py          ← Excel report generation
├── utils.py             ← Shared helpers / logging
├── requirements.txt
└── README.md
```

---

## Setup

```bash
pip install -r requirements.txt
```

---

## Usage

```bash
python main.py
```

Or run the compiled executable (Windows):

```
docket_stamper.exe
```

---

## Build Executable (Windows)

```bash
pip install pyinstaller
pyinstaller --onefile --console main.py
```

The `.exe` will be in the `dist/` folder.  
Copy `dist/main.exe` into the `docket_project/` folder alongside `input_pdfs/` and `stamps/`.

---

## Configuration

Edit the top of `main.py` to change paths:

| Variable | Default | Description |
|----------|---------|-------------|
| `INPUT_DIR` | `input_pdfs/` | Folder with source PDFs |
| `STAMP_PATH` | `stamps/StampTNH.png` | Stamp file path |
| `OUTPUT_DIR` | `Stamped Docs/` | Where stamped PDFs go |
| `REPORT_PATH` | `reports/stamping_report.xlsx` | Excel report location |

---

## Excel Report Columns

| File Name | Stamped | Timestamp | Remarks |
|-----------|---------|-----------|---------|
| invoice_001.pdf | TRUE | 2025-05-17 10:23:01 | Success |
| broken.pdf | FALSE | 2025-05-17 10:23:02 | Corrupted PDF |

---

## Exception Handling

| Situation | Handled? | Remark logged |
|-----------|----------|---------------|
| File not found | ✔ | File not found |
| Permission denied | ✔ | Permission denied |
| Corrupted PDF | ✔ | Corrupted PDF |
| Encrypted PDF | ✔ | Encrypted PDF |
| Empty PDF (0 pages) | ✔ | Empty PDF |
| Missing stamp | ✔ | Stamp missing |
| Invalid stamp format | ✔ | Unsupported format |
| Excel write failure | ✔ | Logged; app continues |

---

## Supported Stamp Formats

- PNG ✔
- JPG / JPEG ✔
- PDF ✔
