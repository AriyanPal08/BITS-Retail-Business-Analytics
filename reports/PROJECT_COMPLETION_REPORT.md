# Project Completion Report — BITS Retail Business Analytics

**Status: PARTIAL.** The repository is arranged into a clean, source-controlled project layout. The supplied workbooks/brief and the preserved legacy archive are excluded from Git. The dashboard code and filter logic are present, but interactive Streamlit UI testing and deployment are not complete.

## Current deliverables

| Deliverable | Status | Location |
|---|---|---|
| Final seven-page report | Complete and visually checked | `reports/ARIYAN PAL ROLL NO 2025EB1100270.pdf` |
| Cleaned transaction CSV | Reproducible from source workbooks | `data/processed/Retail_Cleaned_Dataset.csv` |
| Data cleaning log workbook | Current eight-entry audit | `reports/Data_Cleaning_Log.xlsx` |
| Source profile | Rebuilt by the pipeline | `reports/source_profile.json` |
| Future-date audit | 41 source rows, one exact copy, 40 retained | `data/audit/future_date_audit.json` |
| Preparation notebook | Finds the repository root and runs the pipeline/exporter | `notebooks/Data_Preparation.ipynb` |
| EDA and storytelling notebooks | Current named copies | `notebooks/Exploratory_Analysis.ipynb`, `notebooks/Business_Storytelling.ipynb` |
| Dashboard | Five question views and requested filters implemented; UI test partial | `dashboard/app.py`, `dashboard/components.py`, `dashboard/styles.py` |
| Documentation | README, audit report and license included | Repository root and `reports/` |

## Verification

The source audit confirms future-dated records are included in the supplied 2026 workbook; their provenance is undetermined. They remain flagged in the cleaned data and excluded from historical metrics by default. The 2026 analysis remains within the official 2024–2026 scope.

Prior value-level QA verified the refreshed CSV and Excel outputs. The tracked repository keeps the CSV as the single cleaned dataset and excludes redundant generated Excel copies. The cleaning log workbook remains tracked. Notebook reproduction requires the listed source workbooks in ignored `data/raw/`.

The available runtime did not permit an interactive Streamlit/Plotly UI test. The repository does not claim deployment. Two older duplicate files remain open in an ignored legacy submission folder and were preserved rather than closed or overwritten; close them before manually cleaning that local archive if desired.

## Local setup

Install `requirements.txt`, place the supplied source workbooks/brief in `data/raw/`, and follow the commands in `README.md`. The report can be regenerated with `python -m src.report_generator`; the dashboard runs with `streamlit run dashboard/app.py`.
