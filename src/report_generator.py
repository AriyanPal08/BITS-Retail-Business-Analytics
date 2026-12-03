"""Build the seven-page assignment report with dual-theme Streamlit screenshots and full analysis."""
from pathlib import Path
import json
import shutil
import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image,
)
from src.analytics import summarize

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = ROOT / "reports" / "screenshots"
GITHUB_URL = "https://github.com/AriyanPal08/BITS-Retail-Business-Analytics"
STREAMLIT_PLACEHOLDER = "[ATTACH LIVE STREAMLIT APP URL HERE — e.g. https://bits-retail-intelligence.streamlit.app]"

# Editorial palette harmonized for crisp print/screen PDF legibility
INK = colors.HexColor("#181619")
BODY_INK = colors.HexColor("#2E3135")
MUTED = colors.HexColor("#63676D")
EMBER_GOLD = colors.HexColor("#B87D14")
EMBER_CORAL = colors.HexColor("#C94F55")
MINT = colors.HexColor("#2D6A4E")
ROSE = colors.HexColor("#A64D6D")
SURFACE_WARM = colors.HexColor("#FBF8F3")
SURFACE_MINT = colors.HexColor("#F4F9F6")
SURFACE_DARK = colors.HexColor("#141215")
GRID = colors.HexColor("#DCE2DF")
DARK_FRAME = colors.HexColor("#2B2420")
LIGHT_FRAME = colors.HexColor("#C8DDD1")


def _money_m(n: float) -> str:
    return f"INR {n / 1e6:,.2f}M"


def _money_l(n: float) -> str:
    return f"INR {n / 1e5:,.2f}L"


def _aspect_image(path: Path, max_w: float, max_h: float) -> Image:
    """Return a ReportLab Image scaled proportionally within (max_w, max_h)."""
    with PILImage.open(path) as im:
        w, h = im.size
    ratio = min(max_w / w, max_h / h)
    return Image(str(path), width=w * ratio, height=h * ratio)


def _framed_shot(path: Path, label: str, max_w: float, max_h: float, dark: bool, label_style: ParagraphStyle) -> Table:
    """Wrap a dashboard screenshot with a compact theme badge and clean border."""
    img = _aspect_image(path, max_w - 6, max_h - 14)
    badge = Paragraph(label, label_style)
    t = Table([[badge], [img]], colWidths=[max_w])
    bg = SURFACE_DARK if dark else colors.white
    border = DARK_FRAME if dark else LIGHT_FRAME
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 0.7, border),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (0, 0), 3),
                ("BOTTOMPADDING", (0, 0), (0, 0), 2),
                ("TOPPADDING", (0, 1), (0, 1), 1),
                ("BOTTOMPADDING", (0, 1), (0, 1), 3),
                ("ALIGN", (0, 1), (0, 1), "CENTER"),
            ]
        )
    )
    return t


def _dual_shots(
    left_name: str,
    left_label: str,
    right_name: str,
    right_label: str,
    pagew: float,
    max_h: float,
    st_styles: dict,
) -> Table:
    """Place Midnight Ember (left) and Spring Bloom (right) screenshots side-by-side."""
    col_w = (pagew - 8) / 2.0
    left_card = _framed_shot(SCREENSHOTS_DIR / left_name, left_label, col_w, max_h, True, st_styles["ShotDark"])
    right_card = _framed_shot(SCREENSHOTS_DIR / right_name, right_label, col_w, max_h, False, st_styles["ShotLight"])
    grid = Table([[left_card, "", right_card]], colWidths=[col_w, 8, col_w])
    grid.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return grid


def _styles() -> dict:
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name="KickerX", fontName="Helvetica-Bold", fontSize=7.2, leading=9, textColor=MINT, spaceAfter=2))
    s.add(ParagraphStyle(name="TitleX", fontName="Helvetica-Bold", fontSize=18.5, leading=21.5, textColor=INK, spaceAfter=3))
    s.add(ParagraphStyle(name="H1X", fontName="Helvetica-Bold", fontSize=12.8, leading=15.5, textColor=INK, spaceBefore=2, spaceAfter=3))
    s.add(ParagraphStyle(name="H2X", fontName="Helvetica-Bold", fontSize=9.2, leading=11.5, textColor=MINT, spaceBefore=5, spaceAfter=4))
    s.add(ParagraphStyle(name="BodyX", fontName="Helvetica", fontSize=7.5, leading=9.5, textColor=BODY_INK, spaceAfter=3))
    s.add(ParagraphStyle(name="SmallX", fontName="Helvetica", fontSize=6.8, leading=8.5, textColor=MUTED, spaceAfter=4))
    s.add(ParagraphStyle(name="ShotDark", fontName="Helvetica-Bold", fontSize=6.4, leading=8, textColor=colors.HexColor("#F5D58B")))
    s.add(ParagraphStyle(name="ShotLight", fontName="Helvetica-Bold", fontSize=6.4, leading=8, textColor=MINT))
    s.add(
        ParagraphStyle(
            name="LinkBox",
            fontName="Helvetica",
            fontSize=7.4,
            leading=9.8,
            textColor=INK,
            backColor=SURFACE_MINT,
            borderColor=MINT,
            borderWidth=0.6,
            borderPadding=5,
            spaceBefore=7,
            spaceAfter=7,
        )
    )
    s.add(
        ParagraphStyle(
            name="CalloutX",
            fontName="Helvetica",
            fontSize=7.4,
            leading=9.6,
            textColor=INK,
            backColor=SURFACE_WARM,
            borderColor=EMBER_GOLD,
            borderWidth=0.6,
            borderPadding=5,
            spaceBefore=7,
            spaceAfter=6,
        )
    )
    return s


def _tbl(data: list[list], widths: list[float], font: float = 6.8, pad_v: float = 2.4) -> Table:
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    cmd = [
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), font),
        ("TEXTCOLOR", (0, 0), (-1, -1), BODY_INK),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.25, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]
    if len(data) > 2:
        cmd.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_MINT]))
    t.setStyle(TableStyle(cmd))
    return t


def build_report(output=None) -> Path:
    output = Path(output or ROOT / "reports" / "ARIYAN PAL ROLL NO 2025EB1100270.pdf")
    output.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "data" / "processed" / "Retail_Cleaned_Dataset.csv", parse_dates=["Order_Date"])
    audit = json.loads((ROOT / "reports" / "source_profile.json").read_text(encoding="utf-8"))["future_date_audit"]
    s = summarize(df)
    a = s["annual"]
    same = s["same_period"]
    m = s["monthly"]
    r = s["region"].sort_values("Net_Sales", ascending=False)
    c = s["category"].sort_values("Net_Sales", ascending=False)
    sub = s["subcategory"].sort_values("Net_Sales", ascending=False)
    b = s["discount_bands"]
    corr = s["correlations"]

    st = _styles()
    pagew = A4[0] - 28 * mm
    doc = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title="BITS Retail Business Intelligence and Data Storytelling",
    )

    def p(text: str, style: str = "BodyX") -> Paragraph:
        return Paragraph(text, st[style])

    y24 = a.loc[a.Source_Year.eq(2024)].iloc[0]
    y25 = a.loc[a.Source_Year.eq(2025)].iloc[0]
    y26 = a.loc[a.Source_Year.eq(2026)].iloc[0]
    s26 = same.loc[same.Source_Year.eq(2026)].iloc[0]
    tech = c[c.Category.eq("Technology")].iloc[0]
    furn = c[c.Category.eq("Furniture")].iloc[0]
    off = c[c.Category.eq("Office Supplies")].iloc[0]
    order = ["0%", ">0-10%", ">10-20%", ">20%"]
    b = b.set_index("Discount_Band").reindex(order).reset_index().fillna(0)
    disc = b[b.Discount_Band.eq(">20%")].iloc[0]
    b0 = b[b.Discount_Band.eq("0%")].iloc[0]
    lowreg = r.sort_values("Margin_Pct").iloc[0]
    highreg = r.sort_values("Margin_Pct", ascending=False).iloc[0]
    hist_total_sales = float(c.Net_Sales.sum())
    hist_total_profit = float(c.Estimated_Contribution_Profit.sum())
    hist_margin = 100 * hist_total_profit / hist_total_sales
    hist_tx = int(c.Transactions.sum())

    story = []

    # ── PAGE 1: Cover, Links Box, Dual-Theme Hero & Executive Summary ───────────
    story += [
        p("BITS PILANI DIGITAL · DATA VISUALIZATION AND STORYTELLING · ASSIGNMENT 1", "KickerX"),
        p("Retail Intelligence: From Raw Data to Business Decisions", "TitleX"),
        p(
            f"<b>Author:</b> Ariyan Pal (Roll No. 2025EB1100270) &nbsp;|&nbsp; <b>Scope:</b> 2024–2026 Supplied Files &nbsp;|&nbsp; "
            f"<b>Historical Cutoff:</b> 3 Dec 2026 &nbsp;|&nbsp; <b>Currency:</b> INR &nbsp;|&nbsp; <b>Historical Sample:</b> {hist_tx:,} rows ({_money_m(hist_total_sales)}, {hist_margin:.1f}% margin)",
            "SmallX",
        ),
        p(
            f'<b>PROJECT REPOSITORY &amp; INTERACTIVE DASHBOARD ACCESS</b><br/>'
            f'• <b>GitHub Repository:</b> <a href="{GITHUB_URL}" color="#2D6A4E"><u>{GITHUB_URL}</u></a><br/>'
            f'• <b>Live Streamlit Dashboard URL (Attach Here):</b> <font color="#A64D6D"><b>{STREAMLIT_PLACEHOLDER}</b></font><br/>'
            f'• <b>Local Execution / Cloud Entry Point:</b> <i>streamlit run dashboard/app.py</i> (Python 3.12+ / Streamlit 1.48+ · Themes: Midnight Ember &amp; Spring Bloom)',
            "LinkBox",
        ),
        p("Live Interactive Command Centre — Dual-Theme Showcase (Midnight Ember &amp; Spring Bloom)", "H2X"),
        _dual_shots(
            "me_hero_kpis.png",
            "DARK MODE · MIDNIGHT EMBER (HERO &amp; KPI SUMMARY)",
            "sb_hero_kpis.png",
            "LIGHT MODE · SPRING BLOOM (HERO &amp; KPI SUMMARY)",
            pagew,
            188,
            st,
        ),
        Spacer(1, 5),
        p("Executive Summary", "H1X"),
        p(
            f"Across historical transactions through the 3 December 2026 review cutoff ({hist_tx:,} rows), cumulative net sales reached "
            f"<b>INR {hist_total_sales:,.0f}</b> ({_money_m(hist_total_sales)}) and estimated contribution profit reached "
            f"<b>INR {hist_total_profit:,.0f}</b> ({_money_m(hist_total_profit)}, <b>{hist_margin:.1f}%</b> margin). "
            f"Annual net sales rose <b>{y25.Sales_Growth_Pct:+.1f}%</b> from 2024 ({_money_m(y24.Net_Sales)}) to 2025 ({_money_m(y25.Net_Sales)}). "
            f"Because 2026 is observed only through 3 December ({_money_m(y26.Net_Sales)}), like-for-like Jan 1–Dec 3 comparison against 2025 "
            f"shows <b>{s26.Like_for_Like_Sales_Growth_Pct:+.1f}%</b> sales growth; partial 2026 is never treated as a full-year actual."
        ),
    ]
    p1_rows = [
        ["Period", "Transactions", "Net Sales", "Est. Contribution Profit", "Margin / Growth"],
        ["2024 full source file", f"{int(y24.Transactions):,}", _money_m(y24.Net_Sales), _money_m(y24.Estimated_Contribution_Profit), f"{y24.Estimated_Margin_Pct:.1f}% margin"],
        ["2025 full source file", f"{int(y25.Transactions):,}", _money_m(y25.Net_Sales), _money_m(y25.Estimated_Contribution_Profit), f"{y25.Estimated_Margin_Pct:.1f}% ({y25.Sales_Growth_Pct:+.1f}% YoY)"],
        ["2026 through 3 Dec (YTD)", f"{int(y26.Transactions):,}", _money_m(y26.Net_Sales), _money_m(y26.Estimated_Contribution_Profit), f"{y26.Estimated_Margin_Pct:.1f}% margin"],
        ["2026 vs 2025 (Jan 1–Dec 3)", f"{int(s26.Transactions):,}", _money_m(s26.Net_Sales), _money_m(s26.Estimated_Contribution_Profit), f"{s26.Like_for_Like_Sales_Growth_Pct:+.1f}% LFL YoY"],
    ]
    story += [
        _tbl(p1_rows, [135, 62, 92, 112, pagew - 401]),
        Spacer(1, 4),
        p(
            "<b>Headline Takeaways:</b> (1) Growth is strong across both full-year 2025 and aligned 2026 YTD; (2) Technology drives 78.4% of sales at 15.8% margin, "
            "while Office Supplies achieves 22.0% margin; (3) Transactions above 20% discount (62 rows) sum to negative contribution (INR -8,788; -0.9% margin), "
            "and Central records the lowest regional margin (13.4%).",
            "CalloutX",
        ),
        PageBreak(),
    ]

    # ── PAGE 2: Task 1 & Task 2 (Scope, Integration, Cleaning Log & Audit) ──────
    story += [
        p("TASKS 1 &amp; 2 · ANALYTICAL SCOPE, DATA INTEGRATION &amp; AUDIT LOG", "KickerX"),
        p("Question Framework, Data Preparation &amp; 3 December 2026 Audit", "H1X"),
        p(
            "<b>Task 1 — Management Questions &amp; Measures:</b> The analysis answers the five official management questions using reconciled "
            "transaction-level measures: (Q1) temporal trajectory &amp; seasonality via monthly, annual, and Jan–Dec 3 like-for-like <i>Net_Sales</i>; "
            "(Q2) regional scale vs <i>Estimated_Contribution_Profit</i> and <i>Margin_%</i>; (Q3) category/subcategory revenue and profit concentration; "
            "(Q4) descriptive discount-margin correlation &amp; discount-band totals; and (Q5) two evidence-backed priority tests."
        ),
        p("Task 2 — Source Integration &amp; Validation Summary", "H2X"),
    ]
    src_rows = [
        ["Supplied Table", "Input Rows", "Cleaned / Joined Result & Verification"],
        ["BITS_Retail_2024.xlsx", "362", "360 rows retained (2 exact duplicates removed); dates 1 Jan – 28 Dec 2024"],
        ["BITS_Retail_2025.xlsx", "442", "440 rows retained (2 exact duplicates removed); dates 1 Jan – 28 Dec 2025"],
        ["BITS_Retail_2026.xlsx", "512", "510 rows retained (2 exact duplicates removed); 470 <= Dec 3 + 40 future-dated"],
        ["Product_Master (Master)", "15", "Unique Product_ID; 100% matched; 3 category typos standardized (Source_Category kept)"],
        ["Customer_Master (Master)", "220", "Unique Customer_ID; 100% matched; Consumer, Corporate & Home Office segments"],
    ]
    story += [_tbl(src_rows, [118, 56, pagew - 174]), Spacer(1, 4), p("Data Cleaning &amp; Audit Log (All 8 Entries from Data_Cleaning_Log.xlsx)", "H2X")]

    dq_rows = [
        ["ID", "Scope", "Rows", "Issue & Action Taken", "Justification & Validation"],
        ["DQ-01", "Transactions", "6", "Exact duplicate rows removed (1,316 -> 1,310)", "Order_ID must be unique; all fields matched; PASS"],
        ["DQ-02", "Product_Master", "3", "Standardized Tech / Office Suply / Suppllies", "Obvious typos; original saved in Source_Category; PASS"],
        ["DQ-03", "2026 Dates", "40", "Flagged 40 rows after 2026-12-03; excluded by default", "41 raw (1 dup); provenance undetermined; PASS"],
        ["DQ-04", "Quantity", "67", "IQR 1.5x flags (range 1–12); retained as-is", "Valid source quantities; heuristic only; PASS"],
        ["DQ-05", "Unit_Price", "103", "IQR flags (INR 259.3–56,730); retained as-is", "High-ticket tech items drive upper IQR; PASS"],
        ["DQ-06", "Shipping_Cost", "83", "IQR flags (INR 88.29–989.40); retained as-is", "Matches heavy/multi-unit orders; PASS"],
        ["DQ-07", "Est. Profit", "138", "IQR flags (INR -29,310 to +104,800); retained", "Real net-loss & high-value orders; PASS"],
        ["DQ-08", "Est. Margin", "54", "IQR flags (-56.9% to +81.3%); retained", "Preserves negative-margin discount rows; PASS"],
    ]
    story += [_tbl(dq_rows, [36, 72, 34, 185, pagew - 327], font=6.5, pad_v=2.1), Spacer(1, 4)]

    dates_str = ", ".join(x["date"] for x in audit["dates"])
    story += [
        p("Future-Dated 2026 Source Audit &amp; Financial Definitions", "H2X"),
        p(
            f"<b>3 December 2026 Cutoff Audit:</b> Raw <i>BITS_Retail_2026.xlsx</i> contains <b>{audit['raw_future_rows']}</b> rows dated after 2026-12-03 across "
            f"{len(audit['dates'])} dates ({dates_str}). One is an exact duplicate, leaving <b>{audit['distinct_retained_future_rows']}</b> distinct future-dated rows "
            f"(INR 846,446.92 net sales; INR 119,205.38 est. contribution). Workbook creator metadata shows <i>{audit['source_metadata']['creator']}</i> "
            f"(created {audit['source_metadata']['created']}), which cannot establish whether rows are planned, synthetic, or future extracts. Provenance is "
            "marked <b>undetermined</b>; they are excluded from historical summaries by default and toggled separately in the dashboard."
        ),
        p(
            "<b>Financial Formulas (100% Arithmetic Reconciliation):</b> <i>Gross_Sales</i> = Quantity × Unit_Price; <i>Discount_Amount</i> = Gross_Sales × Discount_Pct; "
            "<i>Net_Sales</i> = Gross_Sales − Discount_Amount; <i>Product_Cost</i> = Quantity × Unit_Cost; <i>Estimated_Contribution_Profit</i> = Net_Sales − Product_Cost − Shipping_Cost; "
            "<i>Estimated_Contribution_Margin</i> = Estimated_Contribution_Profit ÷ Net_Sales. Excludes overhead, taxes, and returns (not audited net profit).",
            "CalloutX",
        ),
        PageBreak(),
    ]

    # ── PAGE 3: Q1 Sales Trend & Seasonality ──────────────────────────────────
    m24 = int(m[m.Source_Year.eq(2024)].sort_values("Net_Sales", ascending=False).iloc[0].Order_Month)
    m25 = int(m[m.Source_Year.eq(2025)].sort_values("Net_Sales", ascending=False).iloc[0].Order_Month)
    m26 = int(m[m.Source_Year.eq(2026)].sort_values("Net_Sales", ascending=False).iloc[0].Order_Month)
    mnames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    story += [
        p("Q1 · TEMPORAL PERFORMANCE &amp; SEASONALITY", "KickerX"),
        p("Q1 | How have sales changed from 2024 to 2026? Are there notable trends or seasonal patterns?", "H1X"),
        _dual_shots(
            "me_q1_charts.png",
            "MIDNIGHT EMBER · Q1 MONTHLY TREND &amp; ANNUAL TOTALS",
            "sb_q1_heatmap.png",
            "SPRING BLOOM · Q1 SEASONALITY HEATMAP &amp; TABLES",
            pagew,
            290,
            st,
        ),
        Spacer(1, 5),
        p("Q1 Supporting Summary Tables (Historical Cutoff Applied)", "H2X"),
    ]
    q1_tbl = [
        ["Analysis View", "2024", "2025", "2026 (to Dec 3)", "Comparison Note"],
        ["Full / Cutoff Net Sales", _money_l(y24.Net_Sales), _money_l(y25.Net_Sales), _money_l(y26.Net_Sales), f"2025 vs 2024: {y25.Sales_Growth_Pct:+.1f}%"],
        ["Same-Cutoff Net Sales (Jan–Dec 3)", _money_l(same.loc[same.Source_Year.eq(2024), "Net_Sales"].iloc[0]), _money_l(same.loc[same.Source_Year.eq(2025), "Net_Sales"].iloc[0]), _money_l(s26.Net_Sales), f"2026 vs 2025 LFL: {s26.Like_for_Like_Sales_Growth_Pct:+.1f}%"],
        ["Est. Contribution Profit & Margin", f"{_money_l(y24.Estimated_Contribution_Profit)} ({y24.Estimated_Margin_Pct:.1f}%)", f"{_money_l(y25.Estimated_Contribution_Profit)} ({y25.Estimated_Margin_Pct:.1f}%)", f"{_money_l(y26.Estimated_Contribution_Profit)} ({y26.Estimated_Margin_Pct:.1f}%)", "Margin expanded +7.2 pp over 2024–2026"],
    ]
    story += [
        _tbl(q1_tbl, [130, 82, 82, 86, pagew - 380]),
        Spacer(1, 5),
        p(
            f"<b>Analytical Reading:</b> Observed net sales scaled strongly across all three periods: full-year 2025 grew <b>{y25.Sales_Growth_Pct:.1f}%</b> over 2024, "
            f"and aligned Jan 1–Dec 3 sales in 2026 surged another <b>{s26.Like_for_Like_Sales_Growth_Pct:.1f}%</b> over the equivalent 2025 window. "
            f"Estimated margin steadily improved from <b>{y24.Estimated_Margin_Pct:.1f}%</b> (2024) to <b>{y25.Estimated_Margin_Pct:.1f}%</b> (2025) and <b>{y26.Estimated_Margin_Pct:.1f}%</b> (2026 YTD). "
            f"Seasonality shows autumn clustering around Sep–Nov—particularly in 2026 when October peaked at <b>INR 23.1L</b>—though peak months vary across years "
            f"({mnames[m24-1]} 2024, {mnames[m25-1]} 2025, {mnames[m26-1]} 2026). The low December 2026 cell reflects 3 days (1–3 Dec) rather than a seasonal drop."
        ),
        PageBreak(),
    ]

    # ── PAGE 4: Q2 Regional Performance ───────────────────────────────────────
    story += [
        p("Q2 · REGIONAL SCALE VS PROFITABILITY", "KickerX"),
        p("Q2 | Which regions generate the highest and lowest sales and profit? Does higher sales always mean higher profitability?", "H1X"),
        _dual_shots(
            "me_q2_scatter.png",
            "MIDNIGHT EMBER · Q2 REGIONAL SCATTER &amp; MARGIN",
            "sb_q2_region.png",
            "SPRING BLOOM · Q2 MARGIN RANKING &amp; SUMMARY",
            pagew,
            290,
            st,
        ),
        Spacer(1, 5),
        p("Regional Performance &amp; Rank Comparison", "H2X"),
    ]
    reg_rows = [["Region", "Transactions", "Net Sales", "Est. Contribution Profit", "Est. Margin", "Sales Rank", "Profit Rank"]]
    for _, row in r.iterrows():
        sr = int(r.Net_Sales.rank(ascending=False, method="min").loc[row.name])
        pr = int(r.Estimated_Contribution_Profit.rank(ascending=False, method="min").loc[row.name])
        reg_rows.append(
            [
                str(row.Region),
                f"{int(row.Transactions):,}",
                f"INR {row.Net_Sales:,.0f}",
                f"INR {row.Estimated_Contribution_Profit:,.0f}",
                f"{row.Margin_Pct:.1f}%",
                str(sr),
                str(pr),
            ]
        )
    story += [
        _tbl(reg_rows, [62, 60, 96, 108, 60, 62, pagew - 448]),
        Spacer(1, 5),
        p(
            f"<b>Analytical Reading:</b> <b>{r.iloc[0].Region}</b> generates the highest net sales (<b>INR {r.iloc[0].Net_Sales:,.0f}</b>) and highest total "
            f"estimated contribution profit (<b>INR {r.iloc[0].Estimated_Contribution_Profit:,.0f}</b>), while <b>{lowreg.Region}</b> records both the lowest sales "
            f"(<b>INR {lowreg.Net_Sales:,.0f}</b>) and lowest total profit (<b>INR {lowreg.Estimated_Contribution_Profit:,.0f}</b>). "
            f"However, <b>higher sales does not automatically guarantee higher margin rate:</b> <b>{highreg.Region}</b> (#2 in sales) achieves the highest contribution margin at "
            f"<b>{highreg.Margin_Pct:.1f}%</b> (vs {r.iloc[0].Region}'s {r.iloc[0].Margin_Pct:.1f}%), whereas <b>{lowreg.Region}</b> trails at just <b>{lowreg.Margin_Pct:.1f}%</b>—a 4.0 percentage-point gap "
            "pointing to differences in category mix, discount intensity, and shipping costs."
        ),
        PageBreak(),
    ]

    # ── PAGE 5: Q3 Product Category & Subcategory Mix ─────────────────────────
    top_sub = sub.sort_values("Estimated_Contribution_Profit", ascending=False).iloc[0]
    bot_sub = sub.sort_values("Estimated_Contribution_Profit", ascending=True).iloc[0]
    story += [
        p("Q3 · PRODUCT CATEGORY &amp; SUBCATEGORY CONTRIBUTION", "KickerX"),
        p("Q3 | Which product categories and subcategories contribute most and least to sales and profit?", "H1X"),
        _dual_shots(
            "me_q3_product.png",
            "MIDNIGHT EMBER · Q3 CATEGORY &amp; SUBCATEGORY MIX",
            "sb_q3_subcat.png",
            "SPRING BLOOM · Q3 SUBCATEGORY SCALE VS MARGIN",
            pagew,
            290,
            st,
        ),
        Spacer(1, 5),
        p("Category Concentration, Margin &amp; Profit Share", "H2X"),
    ]
    cat_rows = [["Category", "Transactions", "Net Sales", "Sales Share", "Est. Contribution Profit", "Profit Share", "Est. Margin"]]
    for _, row in c.iterrows():
        cat_rows.append(
            [
                str(row.Category),
                f"{int(row.Transactions):,}",
                f"INR {row.Net_Sales:,.0f}",
                f"{100 * row.Net_Sales / hist_total_sales:.1f}%",
                f"INR {row.Estimated_Contribution_Profit:,.0f}",
                f"{100 * row.Estimated_Contribution_Profit / hist_total_profit:.1f}%",
                f"{row.Margin_Pct:.1f}%",
            ]
        )
    story += [
        _tbl(cat_rows, [86, 62, 92, 58, 108, 60, pagew - 466]),
        Spacer(1, 5),
        p(
            f"<b>Analytical Reading:</b> <b>Technology</b> overwhelmingly dominates revenue scale at <b>{100 * tech.Net_Sales / hist_total_sales:.1f}%</b> of net sales "
            f"and <b>{100 * tech.Estimated_Contribution_Profit / hist_total_profit:.1f}%</b> of total contribution profit, yet carries the lowest category margin (<b>{tech.Margin_Pct:.1f}%</b>). "
            f"By contrast, <b>Office Supplies</b> generates only <b>{100 * off.Net_Sales / hist_total_sales:.1f}%</b> of sales but achieves the highest margin rate at <b>{off.Margin_Pct:.1f}%</b>, "
            f"while <b>Furniture</b> sits in between at <b>{furn.Margin_Pct:.1f}%</b>. At subcategory granularity, <b>{top_sub.Subcategory}</b> ({top_sub.Category}) contributes the highest absolute "
            f"profit (<b>INR {top_sub.Estimated_Contribution_Profit:,.0f}</b>), whereas <b>{bot_sub.Subcategory}</b> ({bot_sub.Category}) contributes the least (<b>INR {bot_sub.Estimated_Contribution_Profit:,.0f}</b>)."
        ),
        PageBreak(),
    ]

    # ── PAGE 6: Q4 Discount Relationships ─────────────────────────────────────
    story += [
        p("Q4 · DISCOUNT PATTERNS &amp; PROFITABILITY", "KickerX"),
        p("Q4 | What relationship, if any, is visible between discounts, sales and profitability?", "H1X"),
        _dual_shots(
            "me_q4_discounts.png",
            "MIDNIGHT EMBER · Q4 DISCOUNT SCATTER &amp; BAND PROFIT",
            "sb_q4_bands.png",
            "SPRING BLOOM · Q4 DISCOUNT BANDS &amp; CORRELATION",
            pagew,
            290,
            st,
        ),
        Spacer(1, 5),
        p("Discount Band Totals &amp; Descriptive Correlations", "H2X"),
    ]
    band_rows = [["Discount Band", "Transactions", "Mean Discount", "Net Sales", "Est. Contribution Profit", "Est. Margin"]]
    for _, row in b.iterrows():
        band_rows.append(
            [
                str(row.Discount_Band),
                f"{int(row.Transactions):,}",
                f"{100 * row.Mean_Discount_Pct:.1f}%",
                f"INR {row.Net_Sales:,.0f}",
                f"INR {row.Estimated_Contribution_Profit:,.0f}",
                f"{row.Margin_Pct:.1f}%",
            ]
        )
    story += [
        _tbl(band_rows, [76, 66, 72, 102, 118, pagew - 434]),
        Spacer(1, 5),
        p(
            f"<b>Analytical Reading:</b> Across the {hist_tx:,} historical rows, higher discounts exhibit a clear negative association with transaction-level contribution margin "
            f"(Pearson <i>r</i> = <b>{corr['pearson_Discount_Pct_vs_Estimated_Contribution_Margin']:.3f}</b>; Spearman <i>rho</i> = <b>{corr['spearman_Discount_Pct_vs_Estimated_Contribution_Margin']:.3f}</b>), "
            f"while showing virtually zero linear correlation with net sales size (Pearson <i>r</i> = <b>{corr['pearson_Discount_Pct_vs_Net_Sales']:.3f}</b>). "
            f"Transactions in the <b>0%</b> ({b0.Margin_Pct:.1f}% margin) and <b>&gt;0–10%</b> (INR 2.98M contribution) bands sustain healthy profitability, whereas the <b>{int(disc.Transactions)}</b> orders "
            f"above <b>20% discount</b> yield a combined net loss of <b>INR {disc.Estimated_Contribution_Profit:,.0f}</b> (<b>{disc.Margin_Pct:.1f}%</b> margin). "
            "<b>Caution:</b> These associations are purely descriptive—product category, order size, shipping, and promotion selection can confound them."
        ),
        PageBreak(),
    ]

    # ── PAGE 7: Q5 Connected Story, Insights & Recommendations ────────────────
    story += [
        p("Q5 · CONNECTED STORYTELLING &amp; PRIORITY RECOMMENDATIONS", "KickerX"),
        p("Q5 | Based on your analysis, which two actions should management prioritize, and why?", "H1X"),
        _dual_shots(
            "me_q5_decisions.png",
            "MIDNIGHT EMBER · Q5 DECISION EVIDENCE &amp; CARDS",
            "sb_q5_cards.png",
            "SPRING BLOOM · Q5 CONNECTED FINDINGS &amp; ACTIONS",
            pagew,
            240,
            st,
        ),
        Spacer(1, 4),
        p("Task 5 — Three Connected Business Insights (Context -> Finding -> Implication)", "H2X"),
        p(
            f"<b>1. Strong growth requires like-for-like cutoff discipline:</b> Full-year 2025 sales grew <b>{y25.Sales_Growth_Pct:.1f}%</b> over 2024 and Jan–Dec 3 2026 grew "
            f"<b>{s26.Like_for_Like_Sales_Growth_Pct:.1f}%</b> over 2025, with margin lifting to {y26.Estimated_Margin_Pct:.1f}%. <i>Implication:</i> Anchor planning to aligned cutoff windows rather than partial December totals."
        ),
        p(
            f"<b>2. Category scale and margin efficiency diverge sharply:</b> Technology provides <b>{100 * tech.Net_Sales / hist_total_sales:.1f}%</b> of revenue at <b>{tech.Margin_Pct:.1f}%</b> margin, "
            f"while Office Supplies achieves <b>{off.Margin_Pct:.1f}%</b> and Furniture <b>{furn.Margin_Pct:.1f}%</b>. <i>Implication:</i> Protect core Technology volume while optimizing subcategory mix and discounting."
        ),
        p(
            f"<b>3. Margin leakage concentrates in deep markdowns and Central region:</b> The &gt;20% discount band loses <b>INR {abs(disc.Estimated_Contribution_Profit):,.0f}</b> ({disc.Margin_Pct:.1f}% margin), "
            f"and {lowreg.Region} trails all regions at <b>{lowreg.Margin_Pct:.1f}%</b> margin. <i>Implication:</i> Focus controlled experiments on both areas rather than blanket price hikes."
        ),
        p("Task 6 — Two Priority Management Recommendations", "H2X"),
        p(
            f"<b>Action 1 · Pilot Approval Guardrails Above 20% Discount.</b> <b>Evidence:</b> {int(disc.Transactions)} historical orders above 20% discount generated INR {disc.Net_Sales:,.0f} sales "
            f"but <b>INR {disc.Estimated_Contribution_Profit:,.0f}</b> contribution ({disc.Margin_Pct:.1f}% vs {b0.Margin_Pct:.1f}% at 0% discount). "
            "<b>Proposed Action:</b> Require margin-check sign-off above 20% and run a time-boxed test across matched SKUs/regions. <b>Expected Benefit:</b> Reduce negative-margin orders while protecting conversion. "
            "<b>Investigate First &amp; Risk:</b> Check baseline SKU margin, promotion eligibility, and repeat-purchase lift; observational confounding prevents causal proof. <b>KPIs:</b> Contribution margin &amp; profit/order with conversion guardrails.",
            "CalloutX",
        ),
        p(
            f"<b>Action 2 · Diagnose {lowreg.Region} Regional Economics Before Changing Offers.</b> <b>Evidence:</b> {lowreg.Region} delivered <b>{lowreg.Margin_Pct:.1f}%</b> margin across INR {lowreg.Net_Sales:,.0f} sales "
            f"({int(lowreg.Transactions)} orders), 4.0 pp below {highreg.Region} ({highreg.Margin_Pct:.1f}%). <b>Proposed Action:</b> Decompose {lowreg.Region} by category, discount band, order size, and shipping cost per order, then pilot one targeted fix. "
            "<b>Expected Benefit:</b> Lift contribution where regional economics lag without hurting healthy volume. <b>Investigate First &amp; Risk:</b> Verify whether gap persists within identical SKUs/lanes; overhead costs are excluded. <b>KPIs:</b> Regional margin % and profit/transaction.",
            "CalloutX",
        ),
        p(
            f'<b>Limitations &amp; Deliverable Access:</b> Contribution figures omit overhead, taxes, and returns; 40 future-dated 2026 rows remain excluded by default. '
            f'<b>GitHub:</b> <a href="{GITHUB_URL}" color="#2D6A4E"><u>{GITHUB_URL}</u></a> &nbsp;|&nbsp; '
            f'<b>Streamlit App Link:</b> <font color="#A64D6D">{STREAMLIT_PLACEHOLDER}</font>',
            "SmallX",
        ),
    ]

    def decorate(canvas, doc_obj):
        canvas.saveState()
        canvas.setStrokeColor(MINT)
        canvas.setLineWidth(0.75)
        canvas.line(14 * mm, A4[1] - 10 * mm, A4[0] - 14 * mm, A4[1] - 10 * mm)
        canvas.setFont("Helvetica-Bold", 6.8)
        canvas.setFillColor(INK)
        canvas.drawString(14 * mm, A4[1] - 7.5 * mm, "BITS PILANI DIGITAL | RETAIL INTELLIGENCE DASHBOARD REPORT")
        canvas.setFont("Helvetica", 6.6)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(A4[0] - 14 * mm, A4[1] - 7.5 * mm, "Ariyan Pal · 2025EB1100270")
        canvas.setStrokeColor(GRID)
        canvas.line(14 * mm, 10.5 * mm, A4[0] - 14 * mm, 10.5 * mm)
        canvas.setFont("Helvetica", 6.6)
        canvas.setFillColor(MUTED)
        canvas.drawString(14 * mm, 7 * mm, "Data Visualization & Storytelling · Assignment 1 · Midnight Ember & Spring Bloom")
        canvas.drawRightString(A4[0] - 14 * mm, 7 * mm, f"Page {doc_obj.page} of 7")
        canvas.restoreState()

    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
    sub_copy = ROOT / "submission" / "ARIYAN PAL ROLL NO 2025EB1100270.pdf"
    if sub_copy.parent.exists():
        shutil.copy2(output, sub_copy)
    return output


if __name__ == "__main__":
    print(build_report())
