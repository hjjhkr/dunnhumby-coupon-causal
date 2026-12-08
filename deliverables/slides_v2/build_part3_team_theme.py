"""Add Part 3 (design, estimators and main result, four slides) to the team deck, in the team deck's own theme.

Reads  deliverables/slides_v2/team_theme/CM_Final_Project.pptx   the team deck (never modified)
Writes deliverables/CM_Final_Project - Part 3 added.pptx         the same deck with the four Part 3 slides before the backup slide
       deliverables/slides_v2/charts/lines_team.png              the result chart in the team colours
With --export (needs PowerPoint on Windows): deliverables/slides_v2/png/team/Slide*.PNG, one picture per slide, for checking.

Run from the project root:  <venv-python> deliverables/slides_v2/build_part3_team_theme.py [--export]

The wording is the same as Part 3 of the 12-minute deck (slides_content.py). Every number is read from outputs/results.json.
The frame of each slide (progress strip, section label, title, takeaway bar, slide number) is copied from a slide of the team
deck, and all colours are theme colours, so the slides follow the deck's theme if it changes.
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.enum.dml import MSO_THEME_COLOR as TC
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "team_theme" / "CM_Final_Project.pptx"
OUT = ROOT / "deliverables" / "CM_Final_Project - Part 3 added.pptx"
if "--out" in sys.argv:                 # another file name, for when the usual file is open in PowerPoint
    OUT = ROOT / "deliverables" / sys.argv[sys.argv.index("--out") + 1]
CH = HERE / "charts"
CH.mkdir(exist_ok=True)
R = json.loads((ROOT / "outputs" / "results.json").read_text(encoding="utf-8"))

# ------------------------------------------------------------------ numbers
MINUS = "−"
main, BASE = R["main"], R["main"]["base_level"]
W_ = main["windows"]["dr"]
NET = main["net"]["dr"]["during"]


def sg(x, d=1):
    s = f"{abs(x):,.{d}f}"
    return s if float(s.replace(",", "")) == 0 else ("+" if x > 0 else MINUS) + s


def pc(x, d=1):                       # dollars -> signed percent of baseline spending
    return sg(100 * x / BASE, d) + "%"


if not (NET["lo"] <= 0 <= NET["hi"] and W_["holdout"]["est"] > 0):
    sys.exit("The slide wording no longer matches the results (the difference must include zero, the check-window gap must be positive).")

# ------------------------------------------------------------------ theme of the team deck
# Theme colours, used for every shape and text. The hex values are only for the chart picture.
MAROON, GREY, LIGHT, TEAL, GOLD = TC.ACCENT_1, TC.ACCENT_2, TC.ACCENT_3, TC.ACCENT_4, TC.ACCENT_5
INK, INK2, WHITE, WASH = TC.DARK_1, TC.DARK_2, TC.LIGHT_1, TC.LIGHT_2
HEX = {"maroon": "#800000", "grey": "#767676", "light": "#D6D6CE", "teal": "#007396", "ink": "#1A1A1A", "ink2": "#4D4D4D",
       "teal_soft": "#E2EEF2", "maroon_soft": "#F4E5E5"}
FONT = "Open Sans"                    # embedded in the team deck

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Open Sans", "Segoe UI", "Arial", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF", "savefig.facecolor": "#FFFFFF",
    "axes.edgecolor": HEX["grey"], "axes.linewidth": 1.0,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": HEX["light"], "grid.linewidth": 1.0, "axes.axisbelow": True,
    "axes.labelsize": 15, "axes.labelcolor": HEX["ink2"],
    "xtick.color": HEX["ink2"], "ytick.color": HEX["ink2"], "xtick.labelsize": 14, "ytick.labelsize": 14,
    "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 200,
})


def chart_lines(w, h):
    """Weekly levels, with the two main estimates (recipients minus weighted controls) written in their windows."""
    lv = R["levels"]
    ks = np.array(lv["ks"])
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axvspan(-8.5, -0.5, color=HEX["teal_soft"], lw=0)
    ax.axvspan(-0.5, 6.5, color=HEX["maroon_soft"], lw=0)
    ax.plot(ks, lv["control_raw"], color=HEX["grey"], lw=2.2)
    ax.plot(ks, lv["control_balanced"], color=HEX["teal"], lw=3)
    ax.plot(ks, lv["treated"], color=HEX["maroon"], lw=3.4)
    ax.set_ylim(0, 66)
    ax.text(-4.5, 63.5, "no coupons yet", ha="center", va="top", fontsize=15, color=HEX["teal"], fontweight="bold")
    ax.text(3, 63.5, "campaign", ha="center", va="top", fontsize=15, color=HEX["maroon"], fontweight="bold")
    for x, win in ((-4.5, W_["holdout"]), (3, W_["during"])):
        ax.text(x, 37.4, "recipients ahead by", ha="center", va="top", fontsize=13, color=HEX["ink2"])
        ax.text(x, 33.4, pc(win["est"]), ha="center", va="top", fontsize=26, color=HEX["ink"], fontweight="bold")
    ax.text(12.3, lv["treated"][-1] + 2.6, "Recipients", color=HEX["maroon"], fontsize=16, fontweight="bold", va="center")
    ax.text(12.3, lv["control_balanced"][-1] - 3.2, "Controls, weighted", color=HEX["teal"], fontsize=16, fontweight="bold", va="center")
    ax.text(12.3, lv["control_raw"][-1], "Controls, unweighted", color=HEX["grey"], fontsize=16, fontweight="bold", va="center")
    ax.set_xlim(-16.3, 18.6)
    ax.set_xticks([-16, -12, -8, -4, 0, 4, 8, 12])
    ax.set_yticks([0, 20, 40, 60])
    ax.set_yticklabels(["$0", "$20", "$40", "$60"])
    ax.set_xlabel("Weeks relative to the campaign start")
    ax.set_ylabel("Weekly spending per household")
    fig.tight_layout()
    fig.savefig(CH / "lines_team.png")
    plt.close(fig)
    return CH / "lines_team.png"


# ------------------------------------------------------------------ PowerPoint helpers
prs = Presentation(TEMPLATE)
LAYOUT = next(l for l in prs.slide_layouts if l.name == "CONTENT_L")
N_BEFORE = len(prs.slides)

# The frame is copied from the first content slide of the team deck.
_src = list(prs.slides[1].shapes)
F_STRIP, F_LABEL, F_TITLE = _src[0:8], _src[8], _src[9]
F_TAKE_BAR, F_TAKE_TXT, F_NUM = _src[-3], _src[-2], _src[-1]
assert F_STRIP[5].text_frame.text.startswith("3"), "progress strip not where expected"
assert F_TITLE.is_placeholder and F_TAKE_TXT.text_frame.text.startswith("Takeaway"), "frame shapes not where expected"


def new_slide(section, title, takeaway, notes, part=3):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    tree = s.shapes._spTree

    def clone(shape):
        el = copy.deepcopy(shape._element)
        tree.append(el)
        return el

    for i in range(4):                                             # progress strip: the bar and the label of each part
        on = (i + 1 == part)
        for c in clone(F_STRIP[2 * i]).iter(qn("a:schemeClr")):
            c.set("val", "accent1" if on else "accent3")
        r = clone(F_STRIP[2 * i + 1]).find(".//" + qn("a:r"))
        r.find(qn("a:rPr")).set("b", "1" if on else "0")
        for c in r.iter(qn("a:schemeClr")):
            c.set("val", "dk1" if on else "accent2")
    clone(F_LABEL).find(".//" + qn("a:r")).find(qn("a:t")).text = section
    clone(F_TITLE).find(".//" + qn("a:r")).find(qn("a:t")).text = title
    clone(F_TAKE_BAR)
    clone(F_TAKE_TXT).findall(".//" + qn("a:r"))[1].find(qn("a:t")).text = takeaway
    clone(F_NUM)
    s.notes_slide.notes_text_frame.text = notes
    return s


def box(slide, x, y, w, h, fill=WASH, line=None, lw=0.75, shape=MSO_SHAPE.RECTANGLE):
    """A square-cornered box, as in the team deck. With no line given, the outline has the fill colour."""
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.theme_color = fill
    edge = line if line is not None else fill
    if edge is None:
        sh.line.fill.background()
    else:
        sh.line.color.theme_color = edge
        sh.line.width = Pt(lw)
    return sh


def text(slide, x, y, w, h, content, size=16, color=INK, bold=False, align="l", anchor="t", spacing=1.0, after=0):
    """content: a string, or a list of paragraphs; a paragraph is a string or a list of (text, {size, color, bold, spc})."""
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
            f.name, f.size, f.bold = FONT, Pt(o.get("size", size)), o.get("bold", bold)
            f.color.theme_color = o.get("color", color)
            if "spc" in o:                                         # letter spacing, as on the deck's small capital labels
                r._r.get_or_add_rPr().set("spc", str(o["spc"]))
    return tb


def stroke(slide, x1, y1, x2, y2, color=INK2, lw=1.5):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.theme_color = color
    ln.line.width = Pt(lw)
    return ln


def caps(t, color, size=12):
    """A small spaced capital label, as on the team slides."""
    return [(t, {"size": size, "bold": True, "color": color, "spc": 200})]


def timeline(slide, y, h, widths):
    """The five windows as one band. Colours follow the timeline on the team's cohort-design slide. Returns (x, width) per window."""
    segs = [("Earlier history", "from week 17", WASH, INK), ("Baseline", "weeks −16 to −9", LIGHT, INK),
            ("Check window", "weeks −8 to −1", TEAL, WHITE), ("Campaign", "weeks 0 to 6", MAROON, WHITE), ("After", "weeks 7 to 12", GREY, WHITE)]
    x, pos = 0.6, []
    for (head, wk, fill, col), w in zip(segs, widths):
        box(slide, x, y, w, h, fill=fill)
        text(slide, x, y, w, h, [[(head, {"bold": True, "size": 17, "color": col})], [(wk, {"size": 14, "color": col})]], align="c", anchor="m", after=1)
        pos.append((x, w))
        x += w
    return pos


# ================================================================ 3.1 main design and what each window is for
# One slide: Part 1 of the team deck already introduces the windows, so the design and the window roles are shown together.
s = new_slide("3.1  MAIN DESIGN", "Main design: compare changes after adjustment, then test it where the effect must be zero",
              "read the campaign gap against the check-window gap.",
              "This is the main design, on the windows you saw in part one. The history up to nine weeks before the campaign is what we adjust for: "
              "controls are weighted to match the recipients there. The check window validates the adjustment: no coupon has been sent, so the gap "
              "should be close to zero. The campaign weeks give the estimate: a gap larger than in the check window means the coupons had an effect. "
              "For every household we take the change from its own baseline, and compare recipients with weighted controls. This is the idea behind "
              "difference-in-differences, applied after backdoor adjustment. We do this in each of the five cohorts, average them, and bootstrap "
              "over households for the intervals.")
pos = timeline(s, 2.2, 0.8, [2.5, 2.4, 2.5, 2.5, 2.23])
ROLES = [((0, 1), "Adjust", "Controls are weighted to match the recipients here. Changes are measured from the baseline.", INK2, INK),
         ((2, 2), "Validate", "No coupons yet: the gap should be near zero.", TEAL, TEAL),
         ((3, 3), "Estimate", "A gap larger than before means an effect.", MAROON, MAROON),
         ((4, 4), "Not used", "Not part of the main estimate.", GREY, GREY)]
for n, ((a, b), role, body, bar, col) in enumerate(ROLES):
    x0 = pos[a][0]
    w = pos[b][0] + pos[b][1] - x0 - (0.12 if n < len(ROLES) - 1 else 0)
    box(s, x0, 3.08, w, 0.07, fill=bar)
    box(s, x0, 3.2, w, 1.55, fill=WHITE, line=LIGHT)
    text(s, x0 + 0.22, 3.2 + 0.2, w - 0.4, 0.4, role, size=20, bold=True, color=col, anchor="m")
    text(s, x0 + 0.22, 3.2 + 0.64, w - 0.4, 0.8, body, size=15, color=INK2 if col == GREY else INK)
box(s, 0.6, 4.93, 7.0, 1.27, fill=MAROON)
text(s, 0.85, 4.93, 6.5, 1.27, [caps("ESTIMATE", GOLD), [("recipients’ change from baseline ", {"size": 18, "bold": True, "color": WHITE}),
                                                          ("minus", {"size": 18, "bold": True, "color": GOLD}),
                                                          (" weighted controls’ change from baseline", {"size": 18, "bold": True, "color": WHITE})]],
     anchor="m", after=4)
box(s, 7.8, 4.93, 4.93, 1.27, fill=WASH)
text(s, 8.05, 4.93, 4.45, 1.27, [[("Five cohorts", {"bold": True}), (" averaged by households", {"color": INK2})],
                                 [("Bootstrap", {"bold": True}), (f" {R['meta']['boot']:,} draws, 95% intervals", {"color": INK2})]],
     size=15, anchor="m", after=6)

# ================================================================ 3.2 estimators
s = new_slide("3.2  ESTIMATORS", "Four ways to make the controls comparable; the main estimator combines two",
              "doubly robust is chosen for how the method works, not for the number it gives.",
              "We considered four estimators and chose between them by how they work, not by the numbers they give. One: no adjustment. "
              "It ignores each household's previous spending, so it cannot remove the selection. Two: regression adjustment, which predicts from "
              "history what recipients would have spent without coupons. It is valid only if the regression is right. Three: entropy balancing, which "
              "weights the controls until their history matches the recipients'. It is valid only if the weights are right. Four: doubly robust. "
              "It combines two and three, and is valid if either one is right. That is why it is our main estimator.")
EST = [("No adjustment", "Compare the two groups’ raw changes.", "NOT USED", MAROON, "Ignores previous spending."),
       ("Regression adjustment", "Predict spending without coupons.", "NOT USED ALONE", GREY, "Needs the regression to be right."),
       ("Entropy balancing", "Weight the controls so their history matches.", "NOT USED ALONE", GREY, "Needs the weights to be right."),
       ("Doubly robust", "Methods 2 and 3 together.", "USED", GOLD, "Valid if either 2 or 3 is right.")]
cw = (12.13 - 3 * 0.2) / 4
for i, (head, how, verdict, vcol, why) in enumerate(EST):
    x, y, h, on = 0.6 + i * (cw + 0.2), 2.2, 4.05, verdict == "USED"
    box(s, x, y, cw, h, fill=MAROON if on else WASH)
    text(s, x + 0.28, y + 0.28, cw - 0.5, 0.3, [caps(f"METHOD {i + 1}" + ("  ·  MAIN" if on else ""), GOLD if on else GREY)])
    text(s, x + 0.28, y + 0.66, cw - 0.5, 0.85, head, size=21, bold=True, color=WHITE if on else INK)
    text(s, x + 0.28, y + 1.58, cw - 0.5, 0.95, how, size=16, color=WHITE if on else INK2, anchor="m")
    box(s, x + 0.28, y + 2.68, cw - 0.56, 0.02, fill=GOLD if on else LIGHT)
    text(s, x + 0.28, y + 2.84, cw - 0.5, 0.3, [caps(verdict, vcol, size=13)])
    text(s, x + 0.28, y + 3.18, cw - 0.5, 0.65, why, size=16, bold=on, color=WHITE if on else INK)

# ================================================================ 3.3 how the doubly robust estimator works
# Follows one_cohort(method="dr") in the notebook: entropy-balancing weights (a small ridge leaves a tiny imbalance), a regression of the
# change in spending on history fitted on the weighted controls, then the recipients' actual change minus the predicted change.
NETS = {k: pc(main["net"][k]["during"]["est"]) for k in ("ra", "eb", "dr")}
s = new_slide("3.3  DOUBLY ROBUST", "How the doubly robust estimator works",
              "two chances to be right: valid if either the weights or the regression is right.",
              "Here is how it works, in three steps. First, we weight the controls until their shopping history matches the recipients'. "
              "Second, on those weighted controls we fit a regression from history to the change in spending. Third, the regression predicts "
              "each recipient's change without coupons, and the estimate is the actual change minus that prediction. If the weights are right, "
              "the form of the regression does not matter. If the regression is right, it covers any mismatch the weights leave. If both are "
              "wrong, the estimate is still biased, and the check window is our test for that.\n"
              f"If asked: the three adjusted estimators agree. The campaign gap minus the check-window gap is {NETS['ra']} with regression "
              f"adjustment, {NETS['eb']} with entropy balancing and {NETS['dr']} with doubly robust.")
gap = 0.34                                                        # the same three columns in both rows
cw = (12.13 - 2 * gap) / 3
STEPS = [("STEP 1", "Weight the controls", "until their shopping history matches the recipients’."),
         ("STEP 2", "Fit a regression", "on the weighted controls: from history to change in spending."),
         ("STEP 3", "Predict and compare", None)]
y, h = 1.9, 2.65
for i, (step, head, body) in enumerate(STEPS):
    x, on = 0.6 + i * (cw + gap), i == 2
    box(s, x, y, cw, h, fill=MAROON if on else WASH)
    if i < 2:
        box(s, x + cw + (gap - 0.18) / 2, y + h / 2 - 0.2, 0.18, 0.4, fill=GREY, shape=MSO_SHAPE.CHEVRON)
    px, py = x + 0.28, y + 0.2                                   # the small picture at the top of the card
    if i == 0:                                                    # recipients, and controls drawn larger or smaller by weight
        for k in range(4):
            box(s, px + k * 0.32, py + 0.12, 0.26, 0.26, fill=MAROON, shape=MSO_SHAPE.OVAL)
        text(s, px, py + 0.6, 1.4, 0.3, "recipients", size=12, color=MAROON, bold=True)
        cx = px + 1.6
        text(s, cx, py + 0.6, 1.7, 0.3, "controls, weighted", size=12, color=TEAL, bold=True)
        for d in (0.14, 0.42, 0.22, 0.1, 0.32):
            box(s, cx, py + 0.25 - d / 2, d, d, fill=TEAL, shape=MSO_SHAPE.OVAL)
            cx += d + 0.06
    elif i == 1:                                                  # weighted controls and the fitted line
        stroke(s, px, py, px, py + 0.9, color=GREY, lw=1)
        stroke(s, px, py + 0.9, px + 1.75, py + 0.9, color=GREY, lw=1)
        for dx, dy, d in [(0.2, 0.68, 0.12), (0.45, 0.6, 0.2), (0.65, 0.42, 0.1), (0.9, 0.45, 0.24), (1.1, 0.22, 0.14), (1.3, 0.3, 0.1), (1.45, 0.1, 0.18)]:
            box(s, px + dx - d / 2, py + dy - d / 2, d, d, fill=TEAL, shape=MSO_SHAPE.OVAL)
        stroke(s, px + 0.1, py + 0.8, px + 1.65, py + 0.06, color=INK, lw=2)
        text(s, px + 1.95, py, cw - 0.56 - 1.95, 0.9, "one dot per control, sized by its weight", size=12, color=INK2, anchor="m")
    else:                                                         # actual change, predicted change, and the gap between them
        box(s, px, py + 0.1, 1.75, 0.26, fill=WHITE)
        box(s, px + 1.75, py + 0.1, 0.45, 0.26, fill=GOLD)
        box(s, px, py + 0.54, 1.75, 0.26, fill=LIGHT)
        text(s, px + 2.32, py + 0.1, 1.0, 0.26, "actual", size=12, color=WHITE, bold=True, anchor="m")
        text(s, px + 2.32, py + 0.54, 1.0, 0.26, "predicted", size=12, color=WHITE, bold=True, anchor="m")
    text(s, px, y + 1.3, cw - 0.5, 0.25, [caps(step, GOLD if on else GREY)])
    text(s, px, y + 1.58, cw - 0.5, 0.38, head, size=18, bold=True, color=WHITE if on else INK)
    if body:
        text(s, px, y + 1.98, cw - 0.5, 0.5, body, size=14, color=INK2)
    else:
        text(s, px, y + 1.98, cw - 0.5, 0.5, [[("Estimate", {"bold": True, "color": GOLD}), (" = actual change minus the no-coupon prediction.", {"color": WHITE})]], size=14)
WHY = [("VALID", TEAL, "If the weights are right", "The histories match, so the form of the regression does not matter."),
       ("VALID", TEAL, "If the regression is right", "The prediction is right, even where the weights leave a mismatch."),
       ("BIASED", MAROON, "If both are wrong", "Still biased. The check window is our test for this.")]
for i, (verdict, col, head, body) in enumerate(WHY):
    x, y, ww = 0.6 + i * (cw + gap), 4.72, cw
    box(s, x, y, ww, 1.48, fill=WHITE, line=LIGHT)
    box(s, x, y, ww, 0.07, fill=col)
    text(s, x + 0.28, y + 0.24, ww - 0.5, 0.22, [caps(verdict, col)])
    text(s, x + 0.28, y + 0.5, ww - 0.5, 0.32, head, size=16, bold=True)
    text(s, x + 0.28, y + 0.86, ww - 0.5, 0.5, body, size=14, color=INK2)
# ================================================================ 3.4 main result
s = new_slide("3.4  MAIN RESULT", "No detectable lift: recipients were already ahead before any coupon",
              f"difference {pc(NET['est'])} (95% CI {pc(NET['lo'], 0)} to {pc(NET['hi'], 0)}). The interval includes zero: no detectable effect.",
              "Here is the result. Grey is the unweighted control group, far below the recipients. Teal is the same controls after weighting, "
              "and it tracks the recipients before the campaign. If coupons created sales, the maroon line would lift away in the campaign weeks. "
              f"It does not. In numbers: in the eight weeks before the campaign, with no coupon sent, recipients were already {pc(W_['holdout']['est'])} ahead. "
              f"During the campaign they are {pc(W_['during']['est'])} ahead. The difference is {pc(NET['est'])}, with an interval from {pc(NET['lo'], 0)} to "
              f"{pc(NET['hi'], 0)}, so we cannot tell the coupon effect apart from zero. The sensitivity analyses in part four show the same pattern.")
s.shapes.add_picture(str(chart_lines(12.13, 4.3)), Inches(0.6), Inches(1.95), width=Inches(12.13))   # the title is one line here

N_APPENDIX = 0                                                    # slides that stay at the end of the deck, after the team's backup slide

# ------------------------------------------------------------------ Part 3 goes before the team's backup slide, our backup slide after it
ids = prs.slides._sldIdLst
new = list(ids)[N_BEFORE:len(ids) - N_APPENDIX]
last = prs.slides[N_BEFORE - 1]
at = N_BEFORE - 1 if any(sh.has_text_frame and sh.text_frame.text.strip() == "BACKUP" for sh in last.shapes) else N_BEFORE
for el in new:
    ids.remove(el)
for k, el in enumerate(new):
    ids.insert(at + k, el)
prs.save(OUT)
print(f"Wrote {OUT.name}: {len(prs.slides)} slides; Part 3 is slides {at + 1} to {at + len(new)}")

if "--export" in sys.argv:
    png = HERE / "png" / "team"
    png.mkdir(parents=True, exist_ok=True)
    for f in png.glob("*.PNG"):
        f.unlink()
    ps = ("$a = New-Object -ComObject PowerPoint.Application; "
          f"$p = $a.Presentations.Open('{OUT}', $true, $false, $false); "
          f"$p.Export('{png}', 'PNG', 1920, 1080); $p.Close(); if ($a.Presentations.Count -eq 0) {{ $a.Quit() }}")   # leave PowerPoint running if the user has files open
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, timeout=300)
    print(f"Exported {len(list(png.glob('Slide*.PNG')))} slide pictures to {png}")
