import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.platypus.flowables import Flowable

# ── Output directory ──────────────────────────────────────────────────────────
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

# ══════════════════════════════════════════════════════════════════════════════
# COLOUR PALETTE  —  Light document with dark accents (maximum readability)
# ══════════════════════════════════════════════════════════════════════════════
C_WHITE        = colors.HexColor("#FFFFFF")
C_PAGE_BG      = colors.HexColor("#F8FAFC")
C_ROW_ALT      = colors.HexColor("#F1F5F9")

# Brand
C_NAVY         = colors.HexColor("#0F172A")
C_BLUE         = colors.HexColor("#1D4ED8")
C_BLUE_LIGHT   = colors.HexColor("#DBEAFE")
C_BLUE_MID     = colors.HexColor("#3B82F6")

# Text
C_TEXT_DARK    = colors.HexColor("#111827")
C_TEXT_MID     = colors.HexColor("#374151")
C_TEXT_MUTED   = colors.HexColor("#6B7280")
C_WHITE_TEXT   = colors.HexColor("#FFFFFF")

# Risk colours (clearly readable on light bg)
C_LOW_BG       = colors.HexColor("#DCFCE7")
C_LOW_FG       = colors.HexColor("#14532D")
C_LOW_ACC      = colors.HexColor("#16A34A")

C_MED_BG       = colors.HexColor("#FEF3C7")
C_MED_FG       = colors.HexColor("#78350F")
C_MED_ACC      = colors.HexColor("#D97706")

C_HIGH_BG      = colors.HexColor("#FEE2E2")
C_HIGH_FG      = colors.HexColor("#7F1D1D")
C_HIGH_ACC     = colors.HexColor("#DC2626")

C_BORDER       = colors.HexColor("#CBD5E1")
C_BORDER_DARK  = colors.HexColor("#64748B")


def _risk_palette(level: str):
    return {
        "Low":    (C_LOW_BG,  C_LOW_FG,  C_LOW_ACC),
        "Medium": (C_MED_BG,  C_MED_FG,  C_MED_ACC),
        "High":   (C_HIGH_BG, C_HIGH_FG, C_HIGH_ACC),
    }.get(level, (C_PAGE_BG, C_TEXT_DARK, C_BLUE_MID))


# ══════════════════════════════════════════════════════════════════════════════
# CUSTOM FLOWABLES
# ══════════════════════════════════════════════════════════════════════════════

class CoverBanner(Flowable):
    """Clean white centered professional cover banner."""

    def __init__(self, repo_name, generated_at):
        super().__init__()
        self.repo_name    = repo_name
        self.generated_at = generated_at
        self.width        = A4[0] - 40 * mm
        self.height       = 72 * mm

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        cx   = w / 2   # centre x

        # ── White card background with light border ───────────────────────
        c.setFillColor(C_WHITE)
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(1)
        c.roundRect(0, 0, w, h, 8, fill=1, stroke=1)

        # ── Top blue accent bar (thin, full width inside card) ────────────
        c.setFillColor(C_BLUE)
        c.roundRect(0, h - 5, w, 5, 4, fill=1, stroke=0)
        # Fix bottom corners of accent bar (make them square)
        c.rect(0, h - 5, w, 2.5, fill=1, stroke=0)

        # ── Decorative dot cluster — left ─────────────────────────────────
        dot_colors = [
            colors.HexColor("#BFDBFE"),
            colors.HexColor("#93C5FD"),
            colors.HexColor("#60A5FA"),
        ]
        for i, dc in enumerate(dot_colors):
            c.setFillColor(dc)
            c.circle(8 * mm + i * 5, h - 14 * mm, 2.5 - i * 0.4, fill=1, stroke=0)

        # ── Decorative dot cluster — right ────────────────────────────────
        for i, dc in enumerate(reversed(dot_colors)):
            c.setFillColor(dc)
            c.circle(w - 8 * mm - i * 5, h - 14 * mm, 2.5 - i * 0.4, fill=1, stroke=0)

        # ── Main title — centered ─────────────────────────────────────────
        c.setFillColor(C_NAVY)
        c.setFont("Helvetica-Bold", 30)
        c.drawCentredString(cx, h - 20 * mm, "DeepRepoInsight")

        # ── Blue underline beneath title ──────────────────────────────────
        underline_w = 48 * mm
        c.setStrokeColor(C_BLUE_MID)
        c.setLineWidth(2)
        c.line(cx - underline_w / 2, h - 22.5 * mm,
               cx + underline_w / 2, h - 22.5 * mm)

        # ── Subtitle — centered ───────────────────────────────────────────
        c.setFillColor(C_TEXT_MUTED)
        c.setFont("Helvetica", 10.5)
        c.drawCentredString(cx, h - 30 * mm,
                            "Repository Intelligence & Risk Analysis Report")

        # ── Light horizontal rule ─────────────────────────────────────────
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.setLineWidth(0.75)
        c.line(10 * mm, h - 36 * mm, w - 10 * mm, h - 36 * mm)

        # ── Repo name pill (centered) ─────────────────────────────────────
        pill_w  = min(len(self.repo_name) * 5.5 + 24, w - 40 * mm)
        pill_h  = 8 * mm
        pill_x  = cx - pill_w / 2
        pill_y  = h - 48 * mm

        c.setFillColor(colors.HexColor("#EFF6FF"))
        c.setStrokeColor(colors.HexColor("#BFDBFE"))
        c.setLineWidth(0.75)
        c.roundRect(pill_x, pill_y, pill_w, pill_h, 4, fill=1, stroke=1)

        c.setFillColor(C_BLUE)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawCentredString(cx, pill_y + 2.5 * mm, self.repo_name)

        # ── Metadata row — centered ───────────────────────────────────────
        c.setFillColor(C_TEXT_MUTED)
        c.setFont("Helvetica", 8)
        c.drawCentredString(cx, h - 57 * mm,
                            f"Generated  {self.generated_at}")

        # ── Bottom blue accent bar ────────────────────────────────────────
        c.setFillColor(C_BLUE_LIGHT)
        c.roundRect(0, 0, w, 4, 4, fill=1, stroke=0)
        c.rect(0, 2, w, 2, fill=1, stroke=0)


class SectionHeader(Flowable):
    """Light-blue section header bar with optional subtitle."""

    def __init__(self, title, subtitle=None):
        super().__init__()
        self.title    = title
        self.subtitle = subtitle
        self.width    = A4[0] - 40 * mm
        self.height   = 11 * mm if not subtitle else 15 * mm

    def draw(self):
        c = self.canv
        w, h = self.width, self.height

        # Light-blue background
        c.setFillColor(C_BLUE_LIGHT)
        c.roundRect(0, 0, w, h, 3, fill=1, stroke=0)

        # Left accent
        c.setFillColor(C_BLUE)
        c.rect(0, 0, 3.5, h, fill=1, stroke=0)

        # Title
        c.setFillColor(C_BLUE)
        c.setFont("Helvetica-Bold", 11.5)
        y_title = h - 8 * mm if self.subtitle else h / 2 - 4
        c.drawString(8 * mm, y_title, self.title)

        if self.subtitle:
            c.setFillColor(C_TEXT_MUTED)
            c.setFont("Helvetica", 8)
            c.drawString(8 * mm, 2.5 * mm, self.subtitle)


class ScoreBar(Flowable):
    """Horizontal labelled progress bar."""

    def __init__(self, label, value, max_val=100, bar_color=C_BLUE_MID):
        super().__init__()
        self.label     = label
        self.value     = float(value)
        self.max_val   = float(max_val)
        self.bar_color = bar_color
        self.width     = A4[0] - 40 * mm
        self.height    = 9 * mm

    def draw(self):
        c    = self.canv
        w, h = self.width, self.height
        pct  = min(self.value / self.max_val, 1.0) if self.max_val else 0

        # Label
        c.setFillColor(C_TEXT_MID)
        c.setFont("Helvetica", 8.5)
        c.drawString(0, h / 2 - 3, self.label)

        bar_x = 50 * mm
        bar_w = w - bar_x - 18 * mm
        bar_h = 5.5

        # Track (grey)
        c.setFillColor(colors.HexColor("#E2E8F0"))
        c.roundRect(bar_x, h / 2 - bar_h / 2, bar_w, bar_h, 2.5,
                    fill=1, stroke=0)

        # Filled portion
        if pct > 0:
            c.setFillColor(self.bar_color)
            c.roundRect(bar_x, h / 2 - bar_h / 2, bar_w * pct, bar_h,
                        2.5, fill=1, stroke=0)

        # Numeric value (right)
        c.setFillColor(C_TEXT_DARK)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawRightString(w, h / 2 - 3, f"{self.value:.1f} / {int(self.max_val)}")


# ══════════════════════════════════════════════════════════════════════════════
# TABLE BUILDERS
# ══════════════════════════════════════════════════════════════════════════════

def _two_col_table(data: list, col_widths=None):
    """
    Two-column table. data[0] must be the header row.
    Dark navy header, alternating white / light-grey rows, all text readable.
    """
    cw = col_widths or [105 * mm, 55 * mm]
    t  = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        # ── Header ──
        ("BACKGROUND",    (0, 0), (-1, 0),  C_NAVY),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  C_WHITE_TEXT),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  9),
        ("TOPPADDING",    (0, 0), (-1, 0),  8),
        ("BOTTOMPADDING", (0, 0), (-1, 0),  8),
        ("LEFTPADDING",   (0, 0), (-1, 0),  10),
        ("RIGHTPADDING",  (0, 0), (-1, 0),  10),
        ("ALIGN",         (1, 0), (1,  0),  "CENTER"),

        # ── Data rows ──
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [C_WHITE, C_ROW_ALT]),
        ("TEXTCOLOR",     (0, 1), (-1, -1), C_TEXT_DARK),
        ("FONTNAME",      (0, 1), (0,  -1), "Helvetica"),
        ("FONTNAME",      (1, 1), (1,  -1), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 1), (-1, -1), 9),
        ("TOPPADDING",    (0, 1), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
        ("LEFTPADDING",   (0, 1), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 1), (-1, -1), 10),
        ("ALIGN",         (1, 1), (1,  -1), "CENTER"),

        # ── Borders ──
        ("BOX",           (0, 0), (-1, -1), 0.75, C_BORDER_DARK),
        ("LINEBELOW",     (0, 0), (-1,  0), 0.75, C_BORDER_DARK),
        ("LINEBELOW",     (0, 1), (-1, -2), 0.4,  C_BORDER),
    ]))
    return t


def _risk_overview_table(risk: dict):
    """
    5-cell risk KPI table: big value row + label row underneath.
    Colour of the first two cells reflects risk level.
    """
    level        = risk.get("risk_level", "Unknown")
    bg, fg, acc  = _risk_palette(level)

    values = [
        level,
        f"{risk.get('risk_score', 0):.1f} / 100",
        f"{risk.get('complexity_score', 0):.1f}",
        f"{risk.get('documentation_score', 0):.1f} %",
        f"{risk.get('churn_impact', 0):.1f}",
    ]
    labels = ["Risk Level", "Risk Score", "Complexity", "Doc Coverage", "Churn Impact"]

    cw = [34 * mm] * 5
    t  = Table([values, labels], colWidths=cw)
    t.setStyle(TableStyle([
        # ── Values row ──
        # First two cells: risk-coloured bg
        ("BACKGROUND",    (0, 0), (1,  0),  bg),
        ("TEXTCOLOR",     (0, 0), (1,  0),  acc),
        # Remaining cells: page bg
        ("BACKGROUND",    (2, 0), (-1, 0),  C_PAGE_BG),
        ("TEXTCOLOR",     (2, 0), (-1, 0),  C_TEXT_DARK),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0),  17),
        ("ALIGN",         (0, 0), (-1, 0),  "CENTER"),
        ("VALIGN",        (0, 0), (-1, 0),  "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, 0),  12),
        ("BOTTOMPADDING", (0, 0), (-1, 0),  8),

        # ── Labels row ──
        ("BACKGROUND",    (0, 1), (-1, 1),  C_NAVY),
        ("TEXTCOLOR",     (0, 1), (-1, 1),  colors.HexColor("#94A3B8")),
        ("FONTNAME",      (0, 1), (-1, 1),  "Helvetica"),
        ("FONTSIZE",      (0, 1), (-1, 1),  8),
        ("ALIGN",         (0, 1), (-1, 1),  "CENTER"),
        ("TOPPADDING",    (0, 1), (-1, 1),  5),
        ("BOTTOMPADDING", (0, 1), (-1, 1),  5),

        # ── Grid ──
        ("INNERGRID",     (0, 0), (-1, -1), 0.5, C_BORDER),
        ("BOX",           (0, 0), (-1, -1), 1.0, C_BORDER_DARK),
    ]))
    return t


def _hot_files_table(hot_files: list):
    header = [["#", "File Path", "Changes", "Risk"]]
    rows   = []
    for i, hf in enumerate(hot_files[:10], 1):
        churn = hf.get("churn", 0)
        tag   = "High" if churn >= 10 else ("Medium" if churn >= 5 else "Low")
        rows.append([str(i), hf.get("file", "—"), str(churn), tag])

    data = header + rows
    t    = Table(data, colWidths=[8 * mm, 108 * mm, 22 * mm, 22 * mm],
                 repeatRows=1)
    t.setStyle(TableStyle([
        # Header
        ("BACKGROUND",    (0, 0), (-1,  0), C_NAVY),
        ("TEXTCOLOR",     (0, 0), (-1,  0), C_WHITE_TEXT),
        ("FONTNAME",      (0, 0), (-1,  0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1,  0), 9),
        ("ALIGN",         (0, 0), (-1,  0), "CENTER"),
        ("TOPPADDING",    (0, 0), (-1,  0), 7),
        ("BOTTOMPADDING", (0, 0), (-1,  0), 7),

        # Data
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [C_WHITE, C_ROW_ALT]),
        ("TEXTCOLOR",     (0, 1), (-1, -1), C_TEXT_DARK),
        ("FONTNAME",      (0, 1), (0,  -1), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 1), (-1, -1), 8.5),
        ("ALIGN",         (0, 1), (0,  -1), "CENTER"),
        ("ALIGN",         (2, 1), (3,  -1), "CENTER"),
        ("FONTNAME",      (2, 1), (2,  -1), "Helvetica-Bold"),
        ("TOPPADDING",    (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
        ("LEFTPADDING",   (0, 1), (-1, -1), 6),

        # Borders
        ("BOX",           (0, 0), (-1, -1), 0.75, C_BORDER_DARK),
        ("LINEBELOW",     (0, 0), (-1,  0), 0.75, C_BORDER_DARK),
        ("LINEBELOW",     (0, 1), (-1, -2), 0.4,  C_BORDER),
    ]))

    # Per-row risk colour on "Risk" column
    for i, hf in enumerate(hot_files[:10], 1):
        churn = hf.get("churn", 0)
        col   = C_HIGH_ACC if churn >= 10 else (C_MED_ACC if churn >= 5 else C_LOW_ACC)
        t.setStyle(TableStyle([
            ("TEXTCOLOR", (3, i), (3, i), col),
            ("FONTNAME",  (3, i), (3, i), "Helvetica-Bold"),
        ]))
    return t


# ══════════════════════════════════════════════════════════════════════════════
# PAGE FOOTER
# ══════════════════════════════════════════════════════════════════════════════

def _footer_cb(repo_name: str):
    def _draw(canvas, doc):
        canvas.saveState()
        pw = A4[0]
        y  = 11 * mm
        canvas.setStrokeColor(C_BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(20 * mm, y + 5 * mm, pw - 20 * mm, y + 5 * mm)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(C_TEXT_MUTED)
        canvas.drawString(20 * mm, y,
                          "DeepRepoInsight  ·  Repository Intelligence & Risk Analysis")
        canvas.drawRightString(pw - 20 * mm, y,
                               f"Page {doc.page}   ·   {repo_name}")
        canvas.restoreState()
    return _draw


# ══════════════════════════════════════════════════════════════════════════════
# MAIN ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def generate_pdf_report(metrics: dict, risk: dict, repo_name: str) -> str:
    """Generate professional PDF report. Returns saved file path."""

    timestamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename     = f"{repo_name}_report_{timestamp}.pdf"
    filepath     = os.path.join(REPORTS_DIR, filename)
    generated_at = datetime.now().strftime("%d %B %Y  •  %H:%M")

    cb = _footer_cb(repo_name)
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=18 * mm,  bottomMargin=24 * mm,
        onFirstPage=cb,     onLaterPages=cb,
    )

    S     = _styles()
    story = []

    # ── 1. Cover banner ───────────────────────────────────────────────────────
    story.append(CoverBanner(repo_name, generated_at))
    story.append(Spacer(1, 7 * mm))

    # ── 2. Risk Overview ──────────────────────────────────────────────────────
    risk_level  = risk.get("risk_level", "Unknown")
    _, _, acc   = _risk_palette(risk_level)

    story.append(SectionHeader("Risk Overview",
                               "Multi-factor weighted risk score"))
    story.append(Spacer(1, 3 * mm))
    story.append(_risk_overview_table(risk))
    story.append(Spacer(1, 4 * mm))

    story.append(ScoreBar("Overall Risk Score",
                          risk.get("risk_score", 0), 100, acc))
    story.append(ScoreBar("Complexity Score",
                          risk.get("complexity_score", 0), 100, C_BLUE_MID))
    story.append(ScoreBar("Documentation Coverage",
                          risk.get("documentation_score", 0), 100, C_LOW_ACC))
    story.append(ScoreBar("Churn Impact",
                          risk.get("churn_impact", 0), 100, C_MED_ACC))
    story.append(Spacer(1, 4 * mm))

    # Formula callout
    formula = Table(
        [[Paragraph(
            "<b>Risk Formula:</b>   Score = 0.40 × Complexity "
            "+ 0.35 × (100 − DocCoverage) + 0.25 × ChurnImpact",
            ParagraphStyle("f", fontSize=8.5, fontName="Helvetica",
                           textColor=C_TEXT_MID, leading=12)
        )]],
        colWidths=[A4[0] - 40 * mm]
    )
    formula.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_BLUE_LIGHT),
        ("BOX",           (0, 0), (-1, -1), 0.75, C_BLUE),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 10),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(formula)
    story.append(Spacer(1, 8 * mm))

    # ── 3. Code Metrics ───────────────────────────────────────────────────────
    story.append(SectionHeader("Code Metrics", "Static analysis of repository structure"))
    story.append(Spacer(1, 3 * mm))
    story.append(_two_col_table([
        ["Metric",                   "Value"],
        ["Total Files",              str(metrics.get("total_files", 0))],
        ["Python Files",             str(metrics.get("python_files", 0))],
        ["Total Lines of Code",      f"{metrics.get('total_lines', 0):,}"],
        ["Functions Detected",       str(metrics.get("functions", 0))],
        ["Classes Detected",         str(metrics.get("classes", 0))],
        ["Import Statements",        str(metrics.get("imports", 0))],
        ["Documented Functions",     str(metrics.get("documented_functions", 0))],
        ["Undocumented Functions",   str(metrics.get("undocumented_functions", 0))],
        ["Documentation Coverage",   f"{metrics.get('doc_coverage', 0):.1f} %"],
        ["Average Function Length",  f"{metrics.get('avg_function_length', 0)} lines"],
    ]))
    story.append(Spacer(1, 8 * mm))

    # ── 4. Git History ────────────────────────────────────────────────────────
    story.append(SectionHeader("Git History Analysis",
                               "Commit churn and change frequency"))
    story.append(Spacer(1, 3 * mm))
    story.append(_two_col_table([
        ["Metric",                    "Value"],
        ["Total Commits Analysed",    str(metrics.get("total_commits", 0))],
        ["Actively Changed Files",    str(metrics.get("active_files", 0))],
        ["Churn Score",               f"{metrics.get('churn_score', 0):.2f}"],
        ["Total File Change Events",  str(metrics.get("total_file_changes", 0))],
    ]))
    story.append(Spacer(1, 8 * mm))

    # ── 5. High-Churn Files ───────────────────────────────────────────────────
    hot_files = metrics.get("hot_files", [])
    if hot_files:
        story.append(SectionHeader(
            "High-Churn Files",
            "Files modified most frequently — highest defect probability"
        ))
        story.append(Spacer(1, 3 * mm))
        story.append(_hot_files_table(hot_files))
        story.append(Spacer(1, 8 * mm))

    # ── 6. Interpretation Guide ───────────────────────────────────────────────
    story.append(SectionHeader("Interpretation Guide"))
    story.append(Spacer(1, 3 * mm))
    story.append(_two_col_table([
        ["Score Range", "Risk Level  &  Recommended Action"],
        ["0 – 39",      "LOW  —  Codebase is stable. Maintain documentation standards."],
        ["40 – 74",     "MEDIUM  —  Review high-churn files. Improve docstring coverage."],
        ["75 – 100",    "HIGH  —  Immediate refactoring recommended. Prioritise hot files."],
    ], col_widths=[28 * mm, 132 * mm]))
    story.append(Spacer(1, 10 * mm))

    # ── 7. Closing note ───────────────────────────────────────────────────────
    story.append(HRFlowable(
        width="100%", thickness=0.5, color=C_BORDER, spaceAfter=4
    ))
    story.append(Paragraph(
        f"This report was automatically generated by <b>DeepRepoInsight</b> on "
        f"{generated_at}.  Risk scores are computed using a weighted multi-factor "
        "formula combining structural complexity, documentation coverage, and Git "
        "commit churn.",
        ParagraphStyle("note", fontSize=7.5, fontName="Helvetica",
                       textColor=C_TEXT_MUTED, leading=11, alignment=TA_CENTER)
    ))

    doc.build(story)
    print(f"PDF report saved: {filepath}")
    return filepath


# ── Paragraph styles (used internally) ───────────────────────────────────────

def _styles():
    return {
        "body":  ParagraphStyle("body",  fontSize=9,  fontName="Helvetica",
                                textColor=C_TEXT_MID,  spaceAfter=3, leading=13),
        "label": ParagraphStyle("label", fontSize=8,  fontName="Helvetica",
                                textColor=C_TEXT_MUTED, spaceAfter=2),
    }