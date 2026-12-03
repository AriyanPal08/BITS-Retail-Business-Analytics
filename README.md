# BITS Retail Business Intelligence

**BITS Pilani Digital · Data Visualization and Storytelling · Assignment 1**  
**Analysis scope:** 2024–2026 · **Currency:** INR · **Review cutoff:** 3 December 2026

This repository contains the cleaned transaction CSV, reproducible preparation and analysis notebooks, a Streamlit dashboard, the named seven-page report, and the audit materials. The supplied source workbooks and assignment brief stay local and are excluded from Git.

## Repository layout

```text
BITS-Retail-Business-Analytics/
├── dashboard/                  Streamlit app, Plotly charts, styles
├── src/                        Data pipeline, measures, analytics, report, dashboard helpers
├── data/
│   ├── raw/                    Local-only supplied workbooks and assignment files (gitignored)
│   ├── processed/              Retail_Cleaned_Dataset.csv
│   └── audit/                  Future-date audit and generated QA details
├── notebooks/
│   ├── Data_Preparation.ipynb
│   ├── Exploratory_Analysis.ipynb
│   └── Business_Storytelling.ipynb
├── reports/
│   ├── ARIYAN PAL ROLL NO 2025EB1100270.pdf
│   ├── Data_Cleaning_Log.xlsx
│   ├── source_profile.json
│   ├── AUDIT_REPORT.md
│   └── PROJECT_COMPLETION_REPORT.md
├── tests/                      Reproducible checks
├── run_pipeline.py             Rebuild cleaned CSV and source audit
├── create_workbooks.py         Create the optional Excel exports
├── run_qa.py                   Run final integrity checks
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

The local-only `data/archive/` folder preserves older duplicate outputs and the previous nested checkout. It is ignored and is not part of the GitHub project.

## Source files needed to rebuild

Place the supplied files in `data/raw/` using these exact names:

- `BITS_Retail_2024.xlsx`
- `BITS_Retail_2025.xlsx`
- `BITS_Retail_2026.xlsx`
- `BITS_Retail_Master.xlsx`
- `BITS_Retail_Student_Guide.xlsx`
- `BITS_Final_Student_Assignment_and_Rubric.docx`

These inputs are intentionally ignored by Git. The public repository contains no copy of the question files or source workbooks.

## Set up and reproduce

Use Python 3.11 or 3.12. From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_pipeline.py
python create_workbooks.py
python -m src.report_generator
python run_qa.py
```

The pipeline writes `data/processed/Retail_Cleaned_Dataset.csv`, `reports/source_profile.json`, and `data/audit/future_date_audit.json`. The workbook exporter creates the cleaning log workbook and optional cleaned Excel copies. The notebooks run from the repository root; the preparation notebook searches upward for `run_pipeline.py` and checks that the canonical outputs were written.

Run the dashboard locally with:

```powershell
streamlit run dashboard/app.py
```

The dashboard reads the processed CSV and responds to year, region, category, subcategory, and customer segment filters. Future-dated source rows are excluded from historical views by default and can be included with the explicit toggle.

## Date caveat and measure definitions

The supplied 2026 workbook contains 41 raw rows after the review cutoff on 21 dates. One is an exact duplicate; 40 distinct rows are retained and flagged. The source files do not establish whether these records are synthetic/planned data or from a future extract, so their provenance is marked **undetermined**. Historical summaries exclude them by default; they are not represented as observed historical performance. See `data/audit/future_date_audit.json` and `reports/AUDIT_REPORT.md`.

`Net_Sales = Gross_Sales - Discount_Amount`. Estimated contribution profit is `Net_Sales - Product_Cost - Shipping_Cost`; estimated contribution margin is contribution divided by net sales. These estimates omit overhead, tax, returns, and other operating expenses and should not be read as audited net profit.

Dashboard deployment status: **not deployed**. No public URL is claimed.
