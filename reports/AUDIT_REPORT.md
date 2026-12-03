# Independent Audit Report — BITS Retail Business Analytics

**Review cutoff:** 3 December 2026  
**Scope:** supplied 2024–2026 transaction files  
**Status:** analytical outputs and source audit are reproducible; dashboard UI was not run in this environment.

## Future-dated source rows

The original `BITS_Retail_2026.xlsx`, worksheet `Orders_2026`, contains 512 rows. There are **41 source rows dated after 2026-12-03**, on these 21 dates: 2026-12-04 (4), 12-05 (1), 12-06 (1), 12-07 (2), 12-09 (1), 12-11 (1), 12-13 (1), 12-14 (1), 12-16 (1), 12-17 (3), 12-18 (4), 12-19 (1), 12-20 (3), 12-21 (2), 12-22 (1), 12-23 (2), 12-24 (2), 12-25 (1), 12-26 (4), 12-27 (2), and 12-28 (3).

One future-dated row is an exact repeated copy. The pipeline removes that duplicate copy and retains **40 distinct future-dated transactions**, flagged `Date_Status_at_Review`. Their net sales total INR 846,446.92 and estimated contribution totals INR 119,205.38. No row was removed simply for being future-dated.

The records are present in the supplied workbook. The Student Guide states the 2024–2026 scope but does not say whether future rows are synthetic/planned or a future extract. Workbook properties cannot establish provenance. The finding is therefore **provenance undetermined**. Historical reporting excludes these rows by default and does not call them observed historical performance. Details are in `data/audit/future_date_audit.json`.

## Recalculated historical results

Historical summaries use cleaned transactions on or before the review cutoff. Financial measures are calculated from the processed CSV.

| Period | Transactions | Net sales | Estimated contribution | Margin |
|---|---:|---:|---:|---:|
| 2024 | 360 | INR 7,792,246.66 | INR 946,010.83 | 12.14% |
| 2025 | 440 | INR 11,613,237.36 | INR 1,838,594.59 | 15.83% |
| 2026 through Dec 3 | 470 | INR 14,963,085.88 | INR 2,898,660.32 | 19.37% |

2025 sales are 49.04% above 2024. Like-for-like sales through Dec 3 are 46.23% higher in 2026 than 2025; this is a partial-period comparison, not a full-year result or forecast. Estimated contribution is net sales less product cost and transaction shipping. Margin is contribution divided by net sales. These measures omit overhead, taxes, returns and other operating expenses.

The >20% discount band has 62 historical transactions, INR 999,527 net sales, INR -8,788 estimated contribution and -0.879% margin. Its report chart includes a zero baseline and negative range. All findings are descriptive; no causal effect is claimed.

## Preparation and verification

- Input transaction rows: 1,316; exact repeated copies removed: 6; cleaned CSV rows: 1,310.
- Product and customer joins matched all retained rows. Order IDs are unique after duplicate handling. The CSV has no missing cells.
- Sales identity: `Gross_Sales - Discount_Amount = Net_Sales`. Contribution identity: `Net_Sales - Product_Cost - Shipping_Cost = Estimated_Contribution_Profit`.
- The cleaning log workbook has eight entries: duplicate copies, category normalization, future-date treatment, and five IQR reviews. IQR outliers were retained.
- The preparation notebook finds `run_pipeline.py` by searching upward from the notebook directory. The source workbooks must be placed in `data/raw/`; these files are local-only and ignored by Git.
- The three named notebooks are the current copies. The seven-page PDF is `reports/ARIYAN PAL ROLL NO 2025EB1100270.pdf`.
- QA runs through `python run_qa.py`; Streamlit source syntax and pure filtering logic are testable, but live UI behavior was not verified here.
- No dashboard deployment or public URL is claimed.

## Measure and scope safeguards

Annual comparisons do not compare full-year 2025 to partial-year 2026 as if equivalent. The report separates annual totals, monthly patterns and like-for-like period comparisons. Category and regional measures use the same historical rows as the report. Future-dated rows are retained in the prepared CSV and can be included explicitly in the dashboard.
