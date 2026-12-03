from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"
AUDIT_DIR = ROOT / "data" / "audit"
YEARS = (2024, 2025, 2026)
REVIEW_CUTOFF = "2026-12-03"
ANNUAL_FILES = {year: RAW_DIR / f"BITS_Retail_{year}.xlsx" for year in YEARS}
MASTER_FILE = RAW_DIR / "BITS_Retail_Master.xlsx"
GUIDE_FILE = RAW_DIR / "BITS_Retail_Student_Guide.xlsx"
