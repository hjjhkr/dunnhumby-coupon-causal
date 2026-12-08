"""Build the 12-minute, four-part slide deck from outputs/results.json.

Writes:
- deliverables/Do Coupons Create Sales - 12-minute deck.pptx   editable PowerPoint (native text, charts as pictures)
- deliverables/slides_v2/charts/*.png                           the charts, drawn here from results.json
- with --export (needs PowerPoint on Windows):
  deliverables/slides_v2/png/Slide*.PNG                         one picture per slide, for checking
  deliverables/Do Coupons Create Sales - 12-minute deck.html    all slides as one self-contained page of pictures

Run from the project root:  <venv-python> deliverables/slides_v2/build_deck.py [--export]

Every number on the slides is read from outputs/results.json. Change the analysis in the notebook, rerun it,
then rerun this script. Do not type numbers into the slides by hand.
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CH = HERE / "charts"
CH.mkdir(exist_ok=True)
R = json.loads((ROOT / "outputs" / "results.json").read_text(encoding="utf-8"))
NAME = "Do Coupons Create Sales - 12-minute deck"

# ------------------------------------------------------------------ numbers
MINUS = "−"
main, BASE = R["main"], R["main"]["base_level"]
W_ = main["windows"]["dr"]
NET = main["net"]["dr"]["during"]
SENS = {r["key"]: r for r in main["sensitivity"]}
TK = {r["method"]: r for r in R["toolkit"]["table"]}
ROB = {r["check"]: r for r in R["robustness"]["table"]}
AUD = R["design_audit"]
COH = AUD["cohorts"]
FUN, HAB = R["funnel"], R["habit"]
P1 = next(r for r in R["power"]["table"] if r["lift"] == "1%")["households_per_group"]


def sg(x, d=1):
    s = f"{abs(x):,.{d}f}"
    return s if float(s.replace(",", "")) == 0 else ("+" if x > 0 else MINUS) + s


def pc(x, d=1):                       # dollars -> signed percent of baseline spending
    return sg(100 * x / BASE, d) + "%"


def pp(x, d=1):                       # already in percent
    return sg(x, d) + "%"


def usd(x, d=1):
    s = sg(x, d)
    return s[0] + "$" + s[1:] if s[0] in "+" + MINUS else "$" + s


def ci(lo, hi, f=pc, d=0):
    return f"95% CI {f(lo, d)} to {f(hi, d)}"


def includes_zero(lo, hi):
    return lo <= 0 <= hi


# The slides say a few things in words. Stop if the numbers no longer support them.
CLAIMS = {
    "campaign-minus-check interval includes zero": includes_zero(NET["lo"], NET["hi"]),
    "recipients are above controls in the check window": W_["holdout"]["est"] > 0,
    "original-history interval includes zero": includes_zero(SENS["stk"]["during_lo"], SENS["stk"]["during_hi"]),
    "inverse probability weighting is far off on the placebo": abs(TK["Inverse probability weighting (ATT)"]["placebo"]) > 5,
    "the estimate that adjusts for the check window has an interval that includes zero":
        includes_zero(ROB["No check window: adjust on all pre-campaign weeks"]["during_lo"], ROB["No check window: adjust on all pre-campaign weeks"]["during_hi"]),
    "ANCOVA's campaign interval excludes zero and its placebo is more than half the campaign estimate":
        TK["ANCOVA (OLS with covariates)"]["lo"] > 0 and TK["ANCOVA (OLS with covariates)"]["placebo"] > 0.5 * TK["ANCOVA (OLS with covariates)"]["campaign"],
}
bad = [k for k, ok in CLAIMS.items() if not ok]
if bad:
    sys.exit(f"The slide wording no longer matches the results: {bad}")

# ------------------------------------------------------------------ style
BLUE, ORANGE, GREEN = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
GRID, AXIS, SURF, WASH = "#e1e0d9", "#c3c2b7", "#fcfcfb", "#f1f0ea"
BLUE_SOFT, ORANGE_SOFT, GREEN_SOFT = "#e4eefb", "#fdebe2", "#e2f5ee"
FONT = "Arial"

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Segoe UI", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.edgecolor": AXIS, "axes.linewidth": 1.0,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 1.0, "axes.axisbelow": True,
    "axes.labelsize": 15, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 14, "ytick.labelsize": 14,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "legend.frameon": False, "legend.fontsize": 14, "lines.linewidth": 2.6, "savefig.dpi": 200,
})


def save(fig, name):
    fig.savefig(CH / f"{name}.png")
    plt.close(fig)
    return CH / f"{name}.png"


# ------------------------------------------------------------------ charts (sizes in inches = size on the slide)
def chart_naive(w, h):
    n = R["naive"]
    fig, ax = plt.subplots(figsize=(w, h))
    x = np.arange(2)
    a = ax.bar(x - 0.2, [n["treated_before"], n["treated_after"]], 0.38, color=BLUE, label="Ever mailed a campaign")
    b = ax.bar(x + 0.2, [n["never_before"], n["never_after"]], 0.38, color=ORANGE, label="Never mailed")
    for bars in (a, b):
        for r_ in bars:
            ax.text(r_.get_x() + r_.get_width() / 2, r_.get_height() + 1.2, f"${r_.get_height():.0f}", ha="center", fontsize=17, fontweight="bold", color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(["Before any campaign\n(weeks 17–32)", "After campaigns begin\n(weeks 33–101)"], fontsize=15)
    ax.set_ylim(0, 66)
    ax.set_yticks([0, 20, 40, 60])
    ax.set_yticklabels(["$0", "$20", "$40", "$60"])
    ax.set_ylabel("Weekly spending per household")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, handlelength=1, columnspacing=1.4)
    fig.tight_layout()
    return save(fig, "naive")


def chart_selection(w, h):
    c8 = R["selection"]["campaign8"]
    ks = sorted(int(k) for k in c8["p_by_active_weeks"])
    p = [100 * c8["p_by_active_weeks"][str(k)] for k in ks]
    fig, ax = plt.subplots(figsize=(w, h))
    ax.bar(ks, p, 0.72, color=[BLUE if v >= 50 else "#9dc1ee" for v in p])
    for k, v in zip(ks, p):
        if v >= 5:
            ax.text(k, v + 2.5, f"{v:.0f}%", ha="center", fontsize=14, color=INK)
    ax.set_xticks(ks)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 50, 100])
    ax.set_yticklabels(["0%", "50%", "100%"])
    ax.set_xlabel("Weeks with a shopping trip, out of 9 (weeks 35–43)")
    ax.set_ylabel("Share mailed the week-60 campaign")
    fig.tight_layout()
    return save(fig, "selection")


def chart_cohorts(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    y = np.arange(len(COH))[::-1]
    t = [c["treated"] for c in COH]
    ax.barh(y, t, 0.62, color=BLUE)
    for yi, c in zip(y, COH):
        ax.text(c["treated"] + 8, yi, f"{c['treated']:,}", va="center", fontsize=17, fontweight="bold", color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([f"Week {c['cohort']}" for c in COH], fontsize=16)
    ax.set_xlim(0, max(t) * 1.22)
    ax.set_xticks([])
    ax.grid(False)
    ax.spines["bottom"].set_visible(False)
    fig.tight_layout()
    return save(fig, "cohorts")


def chart_rtm(w, h):
    m = R["mean_reversion"]
    wk, sm = np.array(m["weeks"]), np.array(m["smooth"])
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axvspan(35, 43, color=ORANGE_SOFT, lw=0)
    ax.axvspan(60, 66, color=BLUE_SOFT, lw=0)
    ax.plot(wk, m["weekly"], color=BLUE, lw=1.2, alpha=0.35)
    ax.plot(wk, sm, color=BLUE, lw=3)
    ax.hlines(m["selection_window"], 35, 43, color=ORANGE, lw=3)
    ax.hlines(m["between"], 44, 59, color=INK2, lw=3, linestyles=(0, (4, 2)))
    lo, hi = 34, 58
    ax.set_ylim(lo, hi)
    ax.text(39, hi - 1.2, "selection\nwindow", ha="center", va="top", fontsize=14, color=ORANGE, fontweight="bold")
    ax.text(63, hi - 1.2, "campaign", ha="center", va="top", fontsize=14, color=BLUE, fontweight="bold")
    ax.annotate(f"{MINUS}{abs(m['drop_pct']):.0f}% before\nany coupon", xy=(52, m["between"]), xytext=(51.5, lo + 2.2), ha="center", fontsize=15,
                color=INK, fontweight="bold", arrowprops=dict(arrowstyle="-", color=INK2, lw=1.2))
    ax.set_xlim(wk.min(), 72)
    ax.set_yticks([35, 40, 45, 50, 55])
    ax.set_yticklabels([f"${v}" for v in [35, 40, 45, 50, 55]])
    ax.set_xlabel("Week of the data")
    ax.set_ylabel("Weekly spending, week-60 cohort")
    fig.tight_layout()
    return save(fig, "rtm")


def chart_dag(w, h):
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.8)
    ax.axis("off")
    # name: x, y, width, height (data units), label, observed
    nodes = {
        "U": (5.6, 5.3, 3.7, 0.72, "U  household traits", False),
        "H": (1.8, 4.05, 3.2, 1.1, "H\nshopping history", True),
        "T": (1.9, 2.35, 3.1, 1.1, "T\ncampaign mailed", True),
        "Y": (8.9, 2.35, 1.9, 1.1, "Y\nspending", True),
        "R": (4.9, 0.65, 2.3, 1.1, "R\nredemption", True),
        "V": (8.5, 0.65, 2.6, 1.1, "V\nstore visits", False),
    }
    patch = {}
    for k, (x, y, bw, bh, label, obs) in nodes.items():
        fc = {"T": BLUE_SOFT, "Y": BLUE_SOFT, "H": ORANGE_SOFT}.get(k, SURF if obs else WASH)
        patch[k] = FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0,rounding_size=0.14", fc=fc,
                                  ec=INK2 if obs else MUTED, lw=1.6, ls="-" if obs else "--", zorder=3)
        ax.add_patch(patch[k])
        ax.text(x, y, label, ha="center", va="center", fontsize=15.5, color=INK, fontweight="bold" if k in "THY" else "normal", zorder=4, linespacing=1.15)
    edges = [("U", "H"), ("U", "Y"), ("H", "T"), ("H", "Y"), ("T", "R"), ("R", "Y"), ("T", "Y"), ("V", "R"), ("V", "Y")]
    hot = {("H", "T"), ("H", "Y"), ("U", "H"), ("U", "Y")}
    for a_, b_ in edges:
        col, lw = (ORANGE, 3) if (a_, b_) in hot else (BLUE, 3.4) if (a_, b_) == ("T", "Y") else (INK2, 1.8)
        ax.annotate("", xy=nodes[b_][:2], xytext=nodes[a_][:2], zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, patchA=patch[a_], patchB=patch[b_], shrinkA=4, shrinkB=4, mutation_scale=24))
    ax.text(5.5, 2.52, "effect we want", ha="center", va="bottom", fontsize=14.5, color=BLUE, fontweight="bold")
    ax.text(4.9, 3.62, "backdoor path", ha="center", va="bottom", fontsize=14.5, color=ORANGE, fontweight="bold", rotation=-12)
    fig.subplots_adjust(0, 0, 1, 1)
    return save(fig, "dag")


def chart_lines(w, h):
    """Weekly levels, with the two main estimates (recipients minus weighted controls) written in their windows."""
    lv = R["levels"]
    ks = np.array(lv["ks"])
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axvspan(-8.5, -0.5, color=ORANGE_SOFT, lw=0)
    ax.axvspan(-0.5, 6.5, color=BLUE_SOFT, lw=0)
    ax.plot(ks, lv["control_raw"], color=MUTED, lw=2.2)
    ax.plot(ks, lv["control_balanced"], color=ORANGE, lw=3)
    ax.plot(ks, lv["treated"], color=BLUE, lw=3.4)
    ax.set_ylim(0, 66)
    ax.text(-4.5, 63.5, "no coupons yet", ha="center", va="top", fontsize=15, color=ORANGE, fontweight="bold")
    ax.text(3, 63.5, "campaign", ha="center", va="top", fontsize=15, color=BLUE, fontweight="bold")
    for x, win in ((-4.5, W_["holdout"]), (3, W_["during"])):
        ax.text(x, 37.4, "recipients ahead by", ha="center", va="top", fontsize=13, color=INK2)
        ax.text(x, 33.0, pc(win["est"]), ha="center", va="top", fontsize=26, color=INK, fontweight="bold")
    ax.text(12.3, lv["treated"][-1] + 2.6, "Recipients", color=BLUE, fontsize=16, fontweight="bold", va="center")
    ax.text(12.3, lv["control_balanced"][-1] - 3.2, "Controls, weighted", color=ORANGE, fontsize=16, fontweight="bold", va="center")
    ax.text(12.3, lv["control_raw"][-1], "Controls, unweighted", color=MUTED, fontsize=16, fontweight="bold", va="center")
    ax.set_xlim(-16.3, 18.2)
    ax.set_xticks([-16, -12, -8, -4, 0, 4, 8, 12])
    ax.set_yticks([0, 20, 40, 60])
    ax.set_yticklabels(["$0", "$20", "$40", "$60"])
    ax.set_xlabel("Weeks relative to the campaign start")
    ax.set_ylabel("Weekly spending per household")
    fig.tight_layout()
    return save(fig, "lines")


def dot_rows(ax, rows, xlim, unit="$", band=None, label_fs=15.5):
    """rows: (label, check, campaign, lo, hi, is_main). Hollow = check window, filled = campaign."""
    n = len(rows)
    ax.axvline(0, color=AXIS, lw=1.4)
    if band:
        ax.axvspan(-band, band, color=WASH, lw=0)
    for i, (lab, chk, est, lo, hi, is_main) in enumerate(rows):
        y = n - 1 - i
        off = max(abs(est), abs(chk if chk is not None else 0)) > xlim[1]
        if off:
            side = -1 if est < 0 else 1
            ax.scatter(side * (xlim[1] - 0.45 * (xlim[1] - xlim[0]) / 24), y, s=170, marker="<" if side < 0 else ">", color=BLUE, zorder=4)
            ax.text(side * (xlim[1] - 1.2 * (xlim[1] - xlim[0]) / 24), y, f"off the scale: {sg(chk, 0)} before, {sg(est, 0)} during",
                    ha="left" if side < 0 else "right", va="center", fontsize=14, color=INK2)
            continue
        if lo is not None:
            ax.hlines(y, max(lo, xlim[0]), min(hi, xlim[1]), color=BLUE, lw=2.4, alpha=0.45)
        if chk is not None:
            ax.scatter(chk, y, s=190, facecolor=SURF, edgecolor=ORANGE, linewidth=3, zorder=3)
        ax.scatter(est, y, s=190, color=BLUE, zorder=4, edgecolor=SURF, linewidth=1.5)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=label_fs, color=INK)
    for lbl, r in zip(ax.get_yticklabels(), rows[::-1]):
        if r[5]:
            lbl.set_fontweight("bold")
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(*xlim)
    ax.grid(axis="x", color=GRID)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)


def legend_dots(ax, before, during, y=1.02):
    ax.scatter([], [], s=150, facecolor=SURF, edgecolor=ORANGE, linewidth=3, label=before)
    ax.scatter([], [], s=150, color=BLUE, label=during)
    ax.figure.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.01, 1.0), ncol=2, handletextpad=0.3, columnspacing=1.6)


def tk_row(method, label, is_main=False):
    r = TK[method]
    return (label, r["placebo"], r["campaign"], r["lo"], r["hi"], is_main)


def chart_goto(w, h):
    rows = [
        tk_row("Balancing weights + regression (Section 7)", "Doubly robust (main)", True),
        tk_row("ANCOVA (OLS with covariates)", "ANCOVA"),
        tk_row("PS stratification (quintiles)", "Propensity score: stratification"),
        tk_row("PS matching (caliper 0.2 SD)", "Propensity score: matching"),
        tk_row("Covariate adjustment with the PS", "Propensity score: as a covariate"),
        tk_row("Inverse probability weighting (ATT)", "Propensity score: weighting (IPW)"),
    ]
    fig, ax = plt.subplots(figsize=(w, h))
    dot_rows(ax, rows, (-10, 10))
    legend_dots(ax, "Placebo: 8 weeks before (true effect = 0)", "Campaign: weeks 0–6")
    ax.set_xticks([-10, -5, 0, 5, 10])
    ax.set_xticklabels([f"{MINUS}$10", f"{MINUS}$5", "0", "+$5", "+$10"])
    ax.set_xlabel("Estimated effect on weekly spending")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    return save(fig, "goto")


def chart_ml(w, h):
    rows = [
        tk_row("S-learner (linear)", "S-learner (linear)"),
        tk_row("S-learner (gradient boosting)", "S-learner (boosting)"),
        tk_row("T-learner (linear)", "T-learner (linear)"),
        tk_row("T-learner (gradient boosting)", "T-learner (boosting)"),
        tk_row("X-learner (gradient boosting)", "X-learner (boosting)"),
        tk_row("Double ML (lasso)", "Double ML (lasso)"),
        tk_row("Double ML (gradient boosting)", "Double ML (boosting)"),
        tk_row("Doubly robust learner", "Doubly robust learner"),
        tk_row("Causal forest", "Causal forest"),
    ]
    fig, ax = plt.subplots(figsize=(w, h))
    dot_rows(ax, rows, (-10, 10))
    legend_dots(ax, "Placebo: 8 weeks before (true effect = 0)", "Campaign: weeks 0–6")
    ax.set_xticks([-10, -5, 0, 5, 10])
    ax.set_xticklabels([f"{MINUS}$10", f"{MINUS}$5", "0", "+$5", "+$10"])
    ax.set_xlabel("Estimated effect on weekly spending")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    return save(fig, "ml")


def chart_robust(w, h):
    pick = [("Main specification (doubly robust)", "Main specification"),
            ("History from week 1 (original baseline, STK)", "History from week 1"),
            ("Cohorts 60, 73, 85 only", "Cohorts 60 / 73 / 85 only"),
            ("Eligibility: first purchase by week 18", "Eligibility by week 18"),
            ("Controls: later recipients only (cohorts 33, 47, 60)", "Controls: later recipients only"),
            ("Add TypeB-first cohorts (9 cohorts)", "Nine cohorts (add TypeB)"),
            ("Outcome: spending excluding fuel", "Spending without fuel"),
            ("No check window: adjust on all pre-campaign weeks", "Adjust on all weeks (no check)")]
    rows = []
    for k, lab in pick:
        r = ROB[k]
        rows.append((lab, r["holdout"] if r["placebo_valid"] else None, r["during"], r["during_lo"], r["during_hi"], k.startswith("Main")))
    fig, ax = plt.subplots(figsize=(w, h))
    dot_rows(ax, rows, (-12, 22))
    legend_dots(ax, "Check window", "Campaign")
    ax.set_xticks([-10, 0, 10, 20])
    ax.set_xticklabels(["−10%", "0", "+10%", "+20%"])
    ax.set_xlabel("Effect on weekly spending (% of baseline)")
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    return save(fig, "robust")


# ------------------------------------------------------------------ PowerPoint helpers
SW, SH = 13.333, 7.5
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
BLANK = prs.slide_layouts[6]
PARTS = ["1  Problem & data", "2  Variables, assumptions & DAG", "3  Design & main results", "4  Other methods & conclusion"]


def rgb(hexcolor):
    return RGBColor.from_string(hexcolor.lstrip("#").upper())


def text(slide, x, y, w, h, content, size=20, color=INK, bold=False, align="l", anchor="t", spacing=1.08, after=0):
    """content: a string, or a list of paragraphs; a paragraph is a string or a list of (text, {size, color, bold, italic})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.line_spacing = spacing
        p.space_after = Pt(after)
        for run in (para if isinstance(para, list) else [(para, {})]):
            t, o = run if isinstance(run, tuple) else (run, {})
            r = p.add_run()
            r.text = t
            f = r.font
            f.name, f.size, f.bold, f.italic = FONT, Pt(o.get("size", size)), o.get("bold", bold), o.get("italic", False)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def box(slide, x, y, w, h, fill=WASH, line=None, radius=0.06, shape=MSO_SHAPE.ROUNDED_RECTANGLE, lw=1.25):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.shadow.inherit = False
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
    return s


def picture(slide, path, x, y, w):
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))


def new_slide(part, title, notes, title_size=34, sub=None):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(SURF)
    # four-part progress strip
    x0, gap, total = 0.6, 0.12, SW - 1.2
    wseg = (total - 3 * gap) / 4
    for i, lab in enumerate(PARTS):
        on = (i + 1 == part)
        box(s, x0 + i * (wseg + gap), 0.36, wseg, 0.07, fill=BLUE if on else GRID, radius=0.5)
        text(s, x0 + i * (wseg + gap), 0.5, wseg, 0.3, lab, size=12.5, color=INK if on else MUTED, bold=on)
    text(s, 0.6, 0.98, SW - 1.2, 1.25, title, size=title_size, bold=True, anchor="t", spacing=1.02)
    if sub:
        text(s, 0.6, 1.66, SW - 1.2, 0.45, sub, size=19, color=INK2)
    n = len(prs.slides) - 1
    text(s, 0.6, 7.04, 8, 0.3, "Do coupons create sales?  ·  dunnhumby “The Complete Journey”", size=11.5, color=MUTED)
    text(s, SW - 1.6, 7.04, 1.0, 0.3, str(n), size=11.5, color=MUTED, align="r")
    s.notes_slide.notes_text_frame.text = notes
    return s


def tile(slide, x, y, w, h, label, value, sub="", fill=WASH, value_color=INK, value_size=54, label_size=17, sub_size=15):
    """A label, a big value and an optional line below it, centred vertically in the box as one block."""
    box(slide, x, y, w, h, fill=fill)
    paras = [[(label, {"size": label_size, "color": INK2, "bold": True})], [(value, {"size": value_size, "color": value_color, "bold": True})]]
    if sub:
        paras.append([(sub, {"size": sub_size, "color": INK2})])
    text(slide, x + 0.28, y + 0.1, w - 0.56, h - 0.2, paras, anchor="m", spacing=1.0, after=2)


def callout(slide, x, y, w, h, content, fill=BLUE_SOFT, size=20, color=INK, bar=BLUE):
    box(slide, x, y, w, h, fill=fill, radius=0.08)
    box(slide, x, y, 0.09, h, fill=bar, shape=MSO_SHAPE.RECTANGLE)
    text(slide, x + 0.32, y, w - 0.55, h, content, size=size, color=color, anchor="m")


def numbered(slide, x, y, w, h, n, head, body, fill=WASH, head_size=20, body_size=17):
    box(slide, x, y, w, h, fill=fill)
    c = box(slide, x + 0.25, y + (h - 0.56) / 2, 0.56, 0.56, fill=BLUE, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    r.font.name, r.font.size, r.font.bold = FONT, Pt(20), True
    r.font.color.rgb = rgb("#ffffff")
    text(slide, x + 1.0, y + 0.2, w - 1.25, h - 0.4, [[(head, {"bold": True, "size": head_size})], [(body, {"size": body_size, "color": INK2})]], anchor="m", after=3)


exec((HERE / "slides_content.py").read_text(encoding="utf-8"))

out = ROOT / "deliverables" / f"{NAME}.pptx"
prs.save(out)
print(f"Wrote {out.name}: {len(prs.slides)} slides")

# ------------------------------------------------------------------ optional: pictures of the slides, and one HTML page
if "--export" in sys.argv:
    png = HERE / "png"
    png.mkdir(exist_ok=True)
    for f in png.glob("*.PNG"):
        f.unlink()
    ps = ("$a = New-Object -ComObject PowerPoint.Application; "
          f"$p = $a.Presentations.Open('{out}', $true, $false, $false); "
          f"$p.Export('{png}', 'PNG', 1920, 1080); $p.Close(); $a.Quit()")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, timeout=300)
    files = sorted(png.glob("Slide*.PNG"), key=lambda f: int("".join(ch for ch in f.stem if ch.isdigit())))
    notes = [s.notes_slide.notes_text_frame.text for s in prs.slides]
    parts = ['<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
             f"<title>{NAME}</title>",
             "<style>body{margin:0;background:#1b1b1a;font-family:Arial,Helvetica,sans-serif;color:#d8d7d2}"
             "main{max-width:1280px;margin:0 auto;padding:16px}figure{margin:0 0 28px}"
             "img{width:100%;height:auto;display:block;border-radius:6px}"
             "figcaption{font-size:15px;line-height:1.5;padding:10px 4px 0;color:#b9b8b2}figcaption b{color:#fff}</style></head><body><main>"]
    for i, (f, note) in enumerate(zip(files, notes), 1):
        b64 = base64.b64encode(f.read_bytes()).decode()
        note_html = note.replace("&", "&amp;").replace("<", "&lt;")
        parts.append(f'<figure><img alt="Slide {i}" src="data:image/png;base64,{b64}"><figcaption><b>Slide {i}. Speaker notes.</b> {note_html}</figcaption></figure>')
    parts.append("</main></body></html>\n")
    html = ROOT / "deliverables" / f"{NAME}.html"
    html.write_text("\n".join(parts), encoding="utf-8")
    print(f"Exported {len(files)} slide pictures and {html.name} ({html.stat().st_size / 1e6:.1f} MB)")
