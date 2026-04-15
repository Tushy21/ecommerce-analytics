"""
generate_report.py — Professional 1-Page Business Insights PDF
================================================================
Generates a single A4 PDF (insights_report.pdf) using only matplotlib.
No ReportLab, WeasyPrint, or fpdf required.

Run:   python generate_report.py
Output: insights_report.pdf (in project root)

Author: Tushar Chauhan
"""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.patches as patches

# ══════════════════════════════════════════════════════════════════════
# COLOR SCHEME — Muted, professional corporate palette
# ══════════════════════════════════════════════════════════════════════

DARK_BG        = "#1B2631"      # Deep charcoal-navy for header/footer
SECTION_LABEL  = "#2C3E50"      # Section heading color
BODY_TEXT       = "#34495E"      # Body text color
LIGHT_TEXT      = "#7F8C8D"      # Muted secondary text
WHITE           = "#FFFFFF"
PAGE_BG         = "#FFFFFF"

# Card accents — subtle, desaturated
ACCENT_1       = "#2980B9"      # Steel blue
ACCENT_2       = "#27AE60"      # Muted green
ACCENT_3       = "#E67E22"      # Warm amber
ACCENT_4       = "#8E44AD"      # Muted purple

# Card backgrounds — very faint tints
CARD_BG        = "#F7F9FB"      # Near-white for all cards
CARD_BG_ALT    = "#F4F6F7"      # Slightly different for variety
DIVIDER        = "#D5DBDB"      # Subtle divider lines


# ══════════════════════════════════════════════════════════════════════
# BUSINESS METRICS — EDIT YOUR NUMBERS HERE
# ══════════════════════════════════════════════════════════════════════

TOTAL_REVENUE       = "R$ 15.4M"
TOTAL_ORDERS        = "110,197"
OVERALL_AOV         = "R$ 119.98"
REPEAT_RATE         = "3.0%"

CATS_DRIVING_80     = "18"
TOTAL_CATS          = "72"
REPEAT_RATE_NUM     = "3.0"
PEAK_HOUR           = "16"
BUSIEST_DAY         = "Monday"

AUTHOR              = "Tushar Chauhan"
REPORT_DATE         = "April 2026"


# ══════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════════════

def rect(ax, x, y, w, h, color, **kw):
    """Draw a rectangle."""
    ax.add_patch(patches.Rectangle(
        (x, y), w, h, facecolor=color, edgecolor="none",
        transform=ax.transAxes, zorder=kw.get("zorder", 1)
    ))


def rounded_rect(ax, x, y, w, h, color, radius=0.005, zorder=1):
    """Draw a rounded rectangle."""
    ax.add_patch(patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=color, edgecolor="none",
        transform=ax.transAxes, zorder=zorder
    ))


def hline(ax, x1, x2, y, color=DIVIDER, lw=0.6, alpha=0.6):
    """Draw a thin horizontal divider."""
    ax.plot([x1, x2], [y, y], color=color, linewidth=lw,
            alpha=alpha, transform=ax.transAxes, zorder=3)


def text(ax, x, y, s, **kw):
    """Shorthand for ax.text with sensible defaults."""
    defaults = dict(transform=ax.transAxes, zorder=5,
                    fontsize=9, color=BODY_TEXT, va="center", ha="center")
    defaults.update(kw)
    ax.text(x, y, s, **defaults)


# ══════════════════════════════════════════════════════════════════════
# BUILD THE REPORT
# ══════════════════════════════════════════════════════════════════════

def generate_report():

    fig = plt.figure(figsize=(8.27, 11.69), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    rect(ax, 0, 0, 1, 1, PAGE_BG)

    M = 0.05          # page margin (left/right)
    CW = 1 - 2 * M    # content width
    GAP = 0.018        # gap between cards

    # ──────────────────────────────────────────────────────────────
    # HEADER BAND
    # ──────────────────────────────────────────────────────────────
    H_H = 0.095
    H_Y = 1.0 - H_H
    rect(ax, 0, H_Y, 1, H_H, DARK_BG)
    rect(ax, 0, H_Y, 1, 0.0025, ACCENT_1)  # thin accent line at bottom

    text(ax, 0.50, H_Y + H_H * 0.70,
         "E-Commerce Performance Analysis",
         fontsize=18, fontweight="bold", color=WHITE)
    text(ax, 0.50, H_Y + H_H * 0.40,
         "Key Findings & Business Recommendations",
         fontsize=10, color="#AEB6BF")
    text(ax, 0.50, H_Y + H_H * 0.14, AUTHOR,
         fontsize=7.5, color="#7F8C8D")
    text(ax, 0.96, H_Y + H_H * 0.14, REPORT_DATE,
         fontsize=7.5, color="#7F8C8D", ha="right")

    # ──────────────────────────────────────────────────────────────
    # ROW 1 — KPI CARDS
    # ──────────────────────────────────────────────────────────────
    KPI_Y = 0.812
    KPI_H = 0.065
    kpi_w = (CW - 3 * GAP) / 4

    text(ax, M, KPI_Y + KPI_H + 0.010,
         "KEY PERFORMANCE INDICATORS",
         fontsize=8, fontweight="bold", color=SECTION_LABEL, ha="left")

    kpis = [
        (TOTAL_REVENUE, "Total Revenue",       ACCENT_1),
        (TOTAL_ORDERS,  "Total Orders",        ACCENT_2),
        (OVERALL_AOV,   "Average Order Value", ACCENT_3),
        (REPEAT_RATE,   "Repeat Purchase Rate", ACCENT_4),
    ]

    for i, (val, label, accent) in enumerate(kpis):
        x = M + i * (kpi_w + GAP)

        # Card
        rounded_rect(ax, x, KPI_Y, kpi_w, KPI_H, CARD_BG, radius=0.004, zorder=2)

        # Top accent bar (thin 2px)
        rect(ax, x, KPI_Y + KPI_H - 0.003, kpi_w, 0.003, accent, zorder=3)

        # Value
        text(ax, x + kpi_w / 2, KPI_Y + KPI_H * 0.62, val,
             fontsize=18, fontweight="bold", color=accent)

        # Label
        text(ax, x + kpi_w / 2, KPI_Y + KPI_H * 0.20, label,
             fontsize=7, color=LIGHT_TEXT)

    # ──────────────────────────────────────────────────────────────
    # ROW 2 — KEY FINDINGS (3 cards)
    # ──────────────────────────────────────────────────────────────
    F_Y = 0.530
    F_H = 0.245
    f_w = (CW - 2 * GAP) / 3

    text(ax, M, F_Y + F_H + 0.010,
         "KEY FINDINGS",
         fontsize=8, fontweight="bold", color=SECTION_LABEL, ha="left")

    findings = [
        {
            "accent": ACCENT_1,
            "title": "Revenue Concentration",
            "insight": (
                f"Top {CATS_DRIVING_80} of {TOTAL_CATS} categories\n"
                f"drive 80% of total revenue\n"
                f"\u2014 classic Pareto effect."
            ),
            "implication": (
                "Focus promotional spend and\n"
                "inventory depth on these\n"
                "high-impact categories."
            ),
        },
        {
            "accent": ACCENT_2,
            "title": "Retention Opportunity",
            "insight": (
                f"Only {REPEAT_RATE_NUM}% repeat purchase\n"
                f"rate \u2014 97% of customers\n"
                f"are one-time buyers."
            ),
            "implication": (
                "Loyalty programs could\n"
                "significantly lift customer\n"
                "lifetime value (LTV)."
            ),
        },
        {
            "accent": ACCENT_3,
            "title": "Peak Demand Windows",
            "insight": (
                f"Peak orders at {PEAK_HOUR}:00,\n"
                f"busiest day is {BUSIEST_DAY}.\n"
                f"Clear demand patterns."
            ),
            "implication": (
                "Schedule promotions and push\n"
                "notifications during these\n"
                "peak windows."
            ),
        },
    ]

    for i, f in enumerate(findings):
        x = M + i * (f_w + GAP)
        accent = f["accent"]

        # Card background
        rounded_rect(ax, x, F_Y, f_w, F_H, CARD_BG, radius=0.004, zorder=2)

        # Left accent strip
        rect(ax, x, F_Y, 0.005, F_H, accent, zorder=3)

        # ---- Title ----
        title_y = F_Y + F_H - 0.028
        text(ax, x + 0.020, title_y, f["title"],
             fontsize=10.5, fontweight="bold", color=accent, ha="left")

        # ---- Divider ----
        div1_y = title_y - 0.018
        hline(ax, x + 0.015, x + f_w - 0.015, div1_y, color=accent, alpha=0.25)

        # ---- INSIGHT label + text ----
        text(ax, x + 0.020, div1_y - 0.016, "INSIGHT",
             fontsize=6, fontweight="bold", color=accent, alpha=0.7, ha="left")

        text(ax, x + 0.020, div1_y - 0.070, f["insight"],
             fontsize=8.5, color=BODY_TEXT, ha="left", va="center",
             linespacing=1.45)

        # ---- Divider ----
        div2_y = div1_y - 0.120
        hline(ax, x + 0.015, x + f_w - 0.015, div2_y, color=accent, alpha=0.25)

        # ---- IMPLICATION label + text ----
        text(ax, x + 0.020, div2_y - 0.016, "IMPLICATION",
             fontsize=6, fontweight="bold", color=accent, alpha=0.7, ha="left")

        text(ax, x + 0.020, div2_y - 0.065, f["implication"],
             fontsize=8.5, color=BODY_TEXT, ha="left", va="center",
             linespacing=1.45)

    # ──────────────────────────────────────────────────────────────
    # ROW 3 — BUSINESS RECOMMENDATIONS (3 cards)
    # ──────────────────────────────────────────────────────────────
    R_Y = 0.275
    R_H = 0.215
    r_w = (CW - 2 * GAP) / 3

    text(ax, M, R_Y + R_H + 0.010,
         "BUSINESS RECOMMENDATIONS",
         fontsize=8, fontweight="bold", color=SECTION_LABEL, ha="left")

    recs = [
        {
            "accent": ACCENT_1,
            "num": "01",
            "title": "Concentrate\nPromotions",
            "body": (
                f"Focus marketing budget on\n"
                f"the top {CATS_DRIVING_80} categories that\n"
                f"drive 80% of revenue.\n"
                f"Prioritize Health & Beauty\n"
                f"and top-10 earners."
            ),
        },
        {
            "accent": ACCENT_2,
            "num": "02",
            "title": "Launch Retention\nCampaign",
            "body": (
                "Target the 97% one-time\n"
                "buyers with personalized\n"
                "re-engagement emails,\n"
                "loyalty points, and category\n"
                "recommendations."
            ),
        },
        {
            "accent": ACCENT_3,
            "num": "03",
            "title": "Optimise Campaign\nTiming",
            "body": (
                f"Align flash sales with peak\n"
                f"demand at {PEAK_HOUR}:00 on {BUSIEST_DAY}s.\n"
                f"Focus on R$50\u2013100 price\n"
                f"range (highest order\n"
                f"volume)."
            ),
        },
    ]

    for i, r in enumerate(recs):
        x = M + i * (r_w + GAP)
        accent = r["accent"]

        # Card
        rounded_rect(ax, x, R_Y, r_w, R_H, CARD_BG, radius=0.004, zorder=2)

        # Top accent bar
        rect(ax, x, R_Y + R_H - 0.003, r_w, 0.003, accent, zorder=3)

        # Number badge
        badge_x = x + 0.025
        badge_y = R_Y + R_H - 0.028
        ax.add_patch(plt.Circle(
            (badge_x, badge_y), 0.012, facecolor=accent,
            edgecolor="none", transform=ax.transAxes, zorder=4
        ))
        text(ax, badge_x, badge_y, r["num"],
             fontsize=7, fontweight="bold", color=WHITE, zorder=5)

        # Title (to the right of badge)
        text(ax, badge_x + 0.025, badge_y, r["title"],
             fontsize=10, fontweight="bold", color=accent,
             ha="left", linespacing=1.15)

        # Divider
        div_y = R_Y + R_H - 0.065
        hline(ax, x + 0.015, x + r_w - 0.015, div_y, color=accent, alpha=0.25)

        # Body
        text(ax, x + r_w / 2, div_y - 0.068, r["body"],
             fontsize=8.5, color=BODY_TEXT, linespacing=1.45)

    # ──────────────────────────────────────────────────────────────
    # ADDITIONAL INSIGHTS BAR
    # ──────────────────────────────────────────────────────────────
    E_Y = 0.215
    E_H = 0.040
    rounded_rect(ax, M, E_Y, CW, E_H, CARD_BG_ALT, radius=0.004, zorder=2)

    extras = [
        ("Top Category",        "Health & Beauty"),
        ("Best Price Range",    "R$50\u2013100"),
        ("On-Time Delivery",    "90.6%"),
        ("Late Delivery Impact", "\u22121.38 stars"),
    ]

    pill_w = CW / len(extras)
    for i, (label, val) in enumerate(extras):
        cx = M + pill_w * i + pill_w / 2

        # Vertical separator (skip first)
        if i > 0:
            sx = M + pill_w * i
            ax.plot([sx, sx], [E_Y + 0.008, E_Y + E_H - 0.008],
                    color=DIVIDER, linewidth=0.5, transform=ax.transAxes, zorder=3)

        text(ax, cx, E_Y + E_H * 0.65, label,
             fontsize=6.5, color=LIGHT_TEXT)
        text(ax, cx, E_Y + E_H * 0.28, val,
             fontsize=8.5, fontweight="bold", color=SECTION_LABEL)

    # ──────────────────────────────────────────────────────────────
    # FOOTER BAND
    # ──────────────────────────────────────────────────────────────
    FT_H = 0.038
    rect(ax, 0, 0, 1, FT_H, DARK_BG)
    rect(ax, 0, FT_H, 1, 0.002, ACCENT_1, zorder=3)

    text(ax, 0.50, FT_H * 0.45,
         "Data Source: Olist Brazilian E-Commerce Dataset  |  "
         "Tools: Python, Pandas, Matplotlib, Streamlit",
         fontsize=6.5, color="#AEB6BF")

    # ──────────────────────────────────────────────────────────────
    # SAVE
    # ──────────────────────────────────────────────────────────────
    out = "insights_report.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight", pad_inches=0)
    plt.close(fig)
    print(f"\n\u2705  Report saved: {out}")
    print(f"   Open with:  open {out}")


if __name__ == "__main__":
    print("Generating Business Insights Report...")
    generate_report()
