# The slides, in order. Executed by build_deck.py, which defines the helpers and the numbers used here.
# Layout unit: inches on a 13.333 x 7.5 slide. Content area: y from 2.35 to 6.9.

GT = R["graph_test"]
PSR = R["propensity"]
DES = {r["outcome analysed"]: r for r in R["design"]["table"]}
REF = R["dowhy"]["refutations"]
ESS_BY = {int(c["cohort"]): c["control_ess"] for c in R["balance"]["cohorts"]}
ESS_ALL = sum(ESS_BY.values())
C8 = R["selection"]["campaign8"]
POP = AUD["baseline_counts"]
TK_DIFF = [r["campaign"] - r["placebo"] for r in R["toolkit"]["table"] if not r["method"].startswith("Raw")]
TK_CLEAN = sum(abs(r["placebo"]) < 1 for r in R["toolkit"]["table"] if not r["method"].startswith("Raw"))
TK_N = len(TK_DIFF)
CHK, DUR = W_["holdout"], W_["during"]


def stat(slide, x, y, w, h, value, label, fill=WASH, value_color=INK, value_size=38, label_size=18, vw=2.0):
    """A wide tile: a big value on the left, a short label on the right."""
    box(slide, x, y, w, h, fill=fill)
    text(slide, x + 0.3, y, vw, h, value, size=value_size, color=value_color, bold=True, anchor="m")
    text(slide, x + 0.3 + vw, y, w - vw - 0.55, h, label, size=label_size, color=INK2, anchor="m")


def card(slide, x, y, w, h, head, body, fill=WASH, head_color=INK, head_size=21, body_size=18, tag=None, tag_color=BLUE):
    """A card with an optional large tag letter, a bold head and a short body."""
    box(slide, x, y, w, h, fill=fill)
    ty = y + 0.32
    if tag:
        text(slide, x + 0.3, ty, 0.8, 0.8, tag, size=44, color=tag_color, bold=True, anchor="m")
        text(slide, x + 1.0, ty, w - 1.3, 0.8, head, size=head_size + 3, color=head_color, bold=True, anchor="m")
        ty += 1.0
        paras = []
    else:
        paras = [[(head, {"bold": True, "size": head_size, "color": head_color})]]
    text(slide, x + 0.3, ty, w - 0.6, h - (ty - y) - 0.2, paras + [[(b, {"size": body_size, "color": INK if i == 0 else INK2})] for i, b in enumerate(body)], after=8)


# ================================================================ cover
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = rgb(SURF)
box(s, 0, 0, 0.3, SH, fill=BLUE, shape=MSO_SHAPE.RECTANGLE)
text(s, 0.95, 0.8, 11.5, 0.4, "CAUSAL MODELS  ·  FINAL PROJECT", size=16, color=MUTED, bold=True)
text(s, 0.95, 1.3, 11.6, 1.3, "Do coupons create sales?", size=66, bold=True)
text(s, 0.95, 2.7, 10.8, 1.1, "The effect of targeted coupon campaigns on household spending, estimated from dunnhumby’s “The Complete Journey” data",
     size=24, color=INK2, spacing=1.12)
cw = (11.75 - 3 * 0.25) / 4
for i, (head, who) in enumerate([("Problem & data", "Jenny"), ("Variables, assumptions & DAG", "Kaitlyn"),
                                 ("Design & main results", "Steven"), ("Other methods, validation & conclusion", "Victor")]):
    x = 0.95 + i * (cw + 0.25)
    box(s, x, 4.2, cw, 2.6, fill=WASH)
    text(s, x + 0.28, 4.35, 1, 0.7, str(i + 1), size=40, color=BLUE, bold=True)
    text(s, x + 0.28, 5.1, cw - 0.5, 1.0, head, size=19, bold=True, spacing=1.05)
    text(s, x + 0.28, 6.25, cw - 0.5, 0.35, who, size=17, color=INK2)
s.notes_slide.notes_text_frame.text = (
    "Our question is simple: when a retailer mails coupons to selected households, do those households spend more than they "
    "would have without the coupons? We answer it in four parts: the problem and the data, the variables and assumptions, "
    "the main design and results, and then other methods, validation and the conclusion.")

# ================================================================ part 1
s = new_slide(1, "Do targeted coupon campaigns make households spend more?",
              f"The data follow {R['meta']['n_households_all']:,} households at one grocery retailer for two years, with every purchase and "
              f"{R['meta']['n_campaigns']} coupon campaigns. The obvious comparison looks great for coupons: households that were mailed a campaign "
              f"spend about {R['naive']['ratio_after']:.1f} times as much as households that never were. But look at the left pair of bars. The gap is "
              f"just as large, {R['naive']['ratio_before']:.1f} times, before any campaign was sent. So the gap tells us who gets coupons, not what coupons do. "
              "The rest of the talk is about removing that difference.")
stat(s, 0.6, 2.4, 4.5, 1.2, f"{R['meta']['n_households_all']:,}", "households, one grocery retailer")
stat(s, 0.6, 3.75, 4.5, 1.2, "2 years", "of every purchase they made")
stat(s, 0.6, 5.1, 4.5, 1.2, str(R["meta"]["n_campaigns"]), "coupon campaigns, mailed to selected households", vw=1.1)
picture(s, chart_naive(7.4, 3.25), 5.45, 2.3, 7.4)
callout(s, 5.45, 5.7, 7.28, 1.1, [[(f"{R['naive']['ratio_before']:.1f}× before any coupon is sent. ", {"bold": True}),
                                   ("The gap is who gets coupons, not what coupons do.", {})]], size=20)

s = new_slide(1, "No randomization: the retailer mails its most frequent shoppers",
              "Coupons were not assigned at random. This chart takes the largest campaign, which started in week 60, and groups households by how many "
              "of the nine weeks before selection they shopped in. Households that shopped almost every week were nearly always mailed; households that "
              f"rarely shopped almost never were. Shopping frequency alone separates the two groups with an AUC of {C8['auc']:.2f}. "
              "The same habit also drives spending, so any direct comparison is confounded. This is selection bias, and it is the main problem of the project.")
picture(s, chart_selection(7.0, 4.3), 0.6, 2.4, 7.0)
p_hi = 100 * C8["p_by_active_weeks"]["8"]
lo_n = sum(C8["n_by_active_weeks"][k] for k in "012")
p_lo = 100 * sum(C8["p_by_active_weeks"][k] * C8["n_by_active_weeks"][k] for k in "012") / lo_n
tile(s, 8.0, 2.4, 2.28, 2.3, "Shopped 8 of 9 weeks", f"{p_hi:.0f}%", "were mailed", fill=BLUE_SOFT, value_size=48)
tile(s, 10.45, 2.4, 2.28, 2.3, "Shopped 0–2 of 9 weeks", f"{p_lo:.1f}%" if p_lo >= 0.05 else "0%", "were mailed", value_size=48)
callout(s, 8.0, 4.95, 4.73, 1.75, [[("Selection bias. ", {"bold": True}), ("Shopping habit decides who is mailed, and it also drives spending.", {})]],
        fill=ORANGE_SOFT, bar=ORANGE, size=20)

s = new_slide(1, "How the study population was selected", sub="First-time recipients in five cohorts, each compared with households not yet mailed.", notes=(
              f"We start from all {POP['households in data']:,} households. We keep the {POP['eligible households']:,} whose first purchase is in week 16 or earlier, "
              "so that every household has a recorded history from week 17 on. The treated group is the "
              f"{POP['treated households']:,} households whose first campaign was a TypeA campaign, the personalised type. They fall into five cohorts by the week "
              "their campaign started. Each cohort is compared with households that had not been mailed any campaign by that week, "
              "and the five comparisons are then pooled."))
steps = [(f"{POP['households in data']:,}", "households in the data", WASH, INK),
         (f"{POP['eligible households']:,}", "eligible: first purchase by week 16, so history is on record from week 17", WASH, INK),
         (f"{POP['treated households']:,}", "treated: their first campaign is a TypeA campaign", BLUE_SOFT, BLUE)]
for i, (v, lab, fill, col) in enumerate(steps):
    x, y, w = 0.6 + 0.35 * i, 2.4 + 1.13 * i, 6.7 - 0.7 * i
    stat(s, x, y, w, 1.0, v, lab, fill=fill, value_color=col, value_size=36, label_size=17, vw=1.55)
callout(s, 0.6, 5.95, 6.7, 0.85, [[("Controls: ", {"bold": True}), ("households not yet mailed any campaign by that week.", {})]], size=18)
text(s, 7.75, 2.4, 5.0, 0.4, "First-time recipients by start week", size=17, color=INK2, bold=True)
picture(s, chart_cohorts(5.1, 3.9), 7.65, 2.85, 5.1)

s = new_slide(1, "Selection bias, addressed in three steps", sub="Recipients are picked when their shopping is high, so they differ before any coupon.", notes=(
              "Why is this hard? Look at the week-60 cohort. The retailer picked these households on a stretch when they shopped a lot. "
              f"Their spending then fell back by about {abs(R['mean_reversion']['drop_pct']):.0f} percent before any coupon arrived. A naive before-and-after "
              "comparison would blame the coupon for that drop. We respond in three steps. First, controls are households not yet mailed at that date. "
              "Second, we weight the controls so their earlier spending, trips and visit frequency match the recipients. Third, we only use history "
              "the data actually cover, from week 17, and we keep the last eight weeks before each campaign aside as a check."))
text(s, 0.6, 2.35, 6.4, 0.4, "Picked at a high point, spending falls back", size=17, color=INK2, bold=True)
picture(s, chart_rtm(6.4, 3.95), 0.6, 2.8, 6.4)
for i, (head, body) in enumerate([
        ("Not-yet-mailed controls", "Controls had received no campaign by that week"),
        ("Weights to match recipients", "Same spending, trips and visit frequency beforehand"),
        ("Only history on record", "From week 17; the last 8 weeks are kept aside as a check")]):
    numbered(s, 7.35, 2.4 + i * 1.5, 5.38, 1.36, i + 1, head, body, head_size=20, body_size=17)

# ================================================================ part 2
s = new_slide(2, "Treatment, outcome and the variables we adjust for", sub="Unit: a household in a campaign cohort. Weeks are counted from the campaign start.", notes=(
              "Here are the variables. The treatment is being mailed a first TypeA campaign: one if the household is mailed in the start week, "
              "zero if it has not been mailed yet. The outcome is weekly spending in the seven campaign weeks, measured as a change from the household's own "
              "baseline. The control variables are the household's shopping history before the campaign: spending, trips and weeks with a visit, in "
              "eight-week blocks. What we estimate is the average effect on the households that were mailed, in dollars per week and as a percent of "
              "their baseline spending."))
cw3 = (12.13 - 2 * 0.25) / 3
card(s, 0.6, 2.4, cw3, 3.05, "Treatment", ["Mailed a first TypeA campaign", "1 = mailed in the start week", "0 = not mailed yet"], fill=BLUE_SOFT, tag="T")
card(s, 0.6 + cw3 + 0.25, 2.4, cw3, 3.05, "Outcome", ["Weekly spending, campaign weeks 0–6", "as a change from the household’s baseline"], fill=BLUE_SOFT, tag="Y")
card(s, 0.6 + 2 * (cw3 + 0.25), 2.4, cw3, 3.05, "Controls", ["Shopping history before the campaign", "spending, trips, weeks with a visit"], fill=ORANGE_SOFT, tag="H", tag_color=ORANGE)
callout(s, 0.6, 5.7, 12.13, 1.08, [[("Estimand: ", {"bold": True}),
                                    (f"the average effect on households that were mailed (ATT), in $ per week and in % of their baseline spending (${BASE:.0f} a week).", {})]], size=20)

s = new_slide(2, "The causal graph says what to adjust for, and what to leave alone",
              "This is our causal graph. Shopping history H causes both the mailing T and later spending Y. That is a fork, a backdoor path, and we close it "
              "by adjusting for H. The campaign works through redemption R. That is a chain, so we must not adjust for redemption, or we would remove the effect "
              "itself. And redemption is also a collider: it depends on the campaign and on whether the household shopped that week. Comparing redeemers "
              "with non-redeemers opens a false path, which is why redeemers always look good. Household traits U are not observed; they matter only if "
              "history does not capture them.")
picture(s, chart_dag(7.3, 4.4), 0.5, 2.35, 7.3)
for i, (head, body, fill) in enumerate([
        ("Fork   T ← H → Y", "History drives mailing and spending: adjust for H", ORANGE_SOFT),
        ("Chain   T → R → Y", "Redemption carries the effect: do not adjust for it", WASH),
        ("Collider   T → R ← V", "Comparing redeemers opens a false path", WASH)]):
    box(s, 8.05, 2.4 + i * 1.5, 4.68, 1.36, fill=fill)
    text(s, 8.33, 2.4 + i * 1.5, 4.2, 1.36, [[(head, {"bold": True, "size": 21})], [(body, {"size": 17, "color": INK2})]], anchor="m", after=4)

s = new_slide(2, "Four assumptions, and how each one holds up", sub="The weak point is exchangeability, and the check window lets us test it.", notes=(
              "A causal reading needs four assumptions. Consistency and no interference: one household's coupons do not change another's spending; plausible "
              "here. Exchangeability: given history, mailed and not-yet-mailed households are comparable. We can test this in the eight weeks before the campaign, "
              f"where the true effect is zero, and it does not fully hold: recipients are already {pc(CHK['est'])} ahead. Overlap: every recipient needs comparable "
              "controls; that holds overall but is thin in the later cohorts. Model: we use a doubly robust estimator, so either the weights or the outcome "
              "model has to be right, not both. So the weak point is exchangeability, and we report it openly."))
rows = [("Consistency, no interference", "One household’s coupons do not change another’s spending", "Plausible", GREEN_SOFT, GREEN),
        ("Exchangeability given H", "No unmeasured cause of both mailing and spending", f"Not fully: {pc(CHK['est'])} gap before any coupon", ORANGE_SOFT, ORANGE),
        ("Overlap", "Every recipient has comparable controls", f"Thin in later cohorts ({min(ESS_BY.values()):.0f} effective controls)", ORANGE_SOFT, ORANGE),
        ("Correct model", "Weights or outcome model is right", "Doubly robust: one is enough", GREEN_SOFT, GREEN)]
for i, (a, b, c, fill, col) in enumerate(rows):
    y = 2.4 + i * 0.86
    box(s, 0.6, y, 12.13, 0.76, fill=WASH)
    text(s, 0.85, y, 3.5, 0.76, a, size=19, bold=True, anchor="m")
    text(s, 4.4, y, 4.3, 0.76, b, size=17, color=INK2, anchor="m")
    box(s, 8.85, y + 0.09, 3.76, 0.58, fill=fill, radius=0.3)
    box(s, 9.02, y + 0.29, 0.18, 0.18, fill=col, shape=MSO_SHAPE.OVAL)
    text(s, 9.3, y + 0.09, 3.25, 0.58, c, size=15, bold=True, anchor="m")
callout(s, 0.6, 5.95, 12.13, 0.85, [[("The simple graph is rejected: ", {"bold": True}),
                                     (f"spending in the check window still predicts who is mailed (χ² = {GT['check_lr']:.0f}, p < 0.001).", {})]],
        fill=ORANGE_SOFT, bar=ORANGE, size=19)

# ================================================================ part 3
s = new_slide(3, "Main design: compare changes after adjustment, then test it where the effect must be zero",
              "This is the main design. Weeks are counted from each campaign's start. For every household we take the change from its own baseline, "
              "and compare recipients with weighted controls. This is the idea behind difference-in-differences, applied after backdoor adjustment. "
              "We do this in each of the five cohorts, average them, and bootstrap over households for the intervals.",
              title_size=30)
segs = [("Earlier history", "from week 17", 2.7, WASH, INK2), ("Baseline", "weeks −16 to −9", 2.5, WASH, INK2),
        ("Check window", "weeks −8 to −1", 2.5, ORANGE_SOFT, ORANGE), ("Campaign", "weeks 0 to 6", 2.3, BLUE_SOFT, BLUE), ("After", "weeks 7 to 12", 1.83, WASH, INK2)]
x = 0.6
pos = []
for head, wk, w, fill, col in segs:
    box(s, x, 3.3, w - 0.08, 1.15, fill=fill, radius=0.1)
    text(s, x, 3.3, w - 0.08, 1.15, [[(head, {"bold": True, "size": 20, "color": INK if col == INK2 else col})], [(wk, {"size": 16, "color": INK2})]], align="c", anchor="m", after=2)
    pos.append((x, w - 0.08))
    x += w
for (a, b), lab, col in [((0, 1), "Adjust for: spending, trips, visits", INK2), ((2, 2), "No coupons yet: true effect = 0", ORANGE), ((3, 3), "Effect we want", BLUE)]:
    x0, x1 = pos[a][0], pos[b][0] + pos[b][1]
    box(s, x0, 3.08, x1 - x0, 0.06, fill=col, radius=0.5)
    text(s, x0, 2.5, x1 - x0, 0.5, lab, size=17, color=col, bold=True, align="c", anchor="b")
callout(s, 0.6, 4.85, 7.3, 1.9, [[("Estimate = ", {"bold": True}), ("recipients’ change from baseline ", {}), ("minus", {"bold": True}),
                                  (" weighted controls’ change from baseline", {})]], size=21)
text(s, 8.25, 4.85, 4.5, 1.9, [[("Five cohorts, one estimate each", {"bold": True})], [("averaged by number of households", {"color": INK2})],
                                [("Bootstrap over households", {"bold": True})], [(f"{R['meta']['boot']:,} draws, 95% intervals", {"color": INK2})]],
     size=19, anchor="m", after=4)

s = new_slide(3, "What each window is for", sub="Adjust on the past, validate just before the campaign, estimate during it.", notes=(
              "Each window has one job. The history up to nine weeks before the campaign is what we adjust for: controls are weighted to match the "
              "recipients there, and the baseline is the level that changes are measured from. The check window, the eight weeks just before the campaign, "
              "validates the adjustment: no coupon has been sent, so the gap should be close to zero. The campaign weeks give the estimate: a gap larger "
              "than in the check window means the coupons had an effect. The later weeks are not part of the main estimate."))
segs = [("Earlier history", "from week 17", 2.5, WASH, INK2), ("Baseline", "weeks −16 to −9", 2.4, WASH, INK2),
        ("Check window", "weeks −8 to −1", 2.5, ORANGE_SOFT, ORANGE), ("Campaign", "weeks 0 to 6", 2.5, BLUE_SOFT, BLUE), ("After", "weeks 7 to 12", 2.23, WASH, INK2)]
x = 0.6
pos = []
for head, wk, w, fill, col in segs:
    box(s, x, 2.45, w - 0.08, 1.05, fill=fill, radius=0.1)
    text(s, x, 2.45, w - 0.08, 1.05, [[(head, {"bold": True, "size": 20, "color": INK if col == INK2 else col})], [(wk, {"size": 16, "color": INK2})]], align="c", anchor="m", after=2)
    pos.append((x, w - 0.08))
    x += w
ROLES = [((0, 1), "Adjust", "Controls are weighted to match the recipients here. Changes are measured from the baseline.", WASH, INK),
         ((2, 2), "Validate", "No coupons yet: the gap should be near zero.", ORANGE_SOFT, ORANGE),
         ((3, 3), "Estimate", "A gap larger than before means an effect.", BLUE_SOFT, BLUE),
         ((4, 4), "Not used", "Not part of the main estimate.", WASH, MUTED)]
for (a, b), role, body, fill, col in ROLES:
    x0, x1 = pos[a][0], pos[b][0] + pos[b][1]
    box(s, x0, 3.6, x1 - x0, 0.06, fill=INK2 if col == INK else col, radius=0.5)
    box(s, x0, 3.75, x1 - x0, 2.0, fill=fill)
    text(s, x0 + 0.26, 3.75 + 0.24, x1 - x0 - 0.5, 0.45, role, size=23, bold=True, color=col, anchor="m")
    text(s, x0 + 0.26, 3.75 + 0.75, x1 - x0 - 0.5, 1.0, body, size=17, color=INK2 if col == MUTED else INK, anchor="m")
callout(s, 0.6, 5.98, 12.13, 0.85, [[("How to read the result: ", {"bold": True}),
                                     ("the campaign gap, compared with the check-window gap.", {})]], size=20)

s = new_slide(3, "Four ways to make the controls comparable; the main estimator combines two",
              "We considered four estimators and chose between them by how they work, not by the numbers they give. One: no adjustment. "
              "It ignores each household's previous spending, so it cannot remove the selection. Two: regression adjustment, which predicts from "
              "history what recipients would have spent without coupons. It is valid only if the regression is right. Three: entropy balancing, which "
              "weights the controls until their history matches the recipients'. It is valid only if the weights are right. Four: doubly robust. "
              "It combines two and three, and is valid if either one is right. That is why it is our main estimator.", title_size=30)
EST = [("No adjustment", "Compare the two groups’ raw changes.", "NOT USED", ORANGE, "Ignores previous spending."),
       ("Regression adjustment", "Predict spending without coupons.", "NOT USED ALONE", INK2, "Needs the regression to be right."),
       ("Entropy balancing", "Weight the controls so their history matches.", "NOT USED ALONE", INK2, "Needs the weights to be right."),
       ("Doubly robust", "Methods 2 and 3 together.", "USED", BLUE, "Valid if either 2 or 3 is right.")]
cw = (12.13 - 3 * 0.2) / 4
for i, (head, how, verdict, vcol, why) in enumerate(EST):
    x, y, h, is_main = 0.6 + i * (cw + 0.2), 2.35, 3.5, verdict == "USED"
    box(s, x, y, cw, h, fill=BLUE_SOFT if is_main else WASH, line=BLUE if is_main else None, lw=2)
    text(s, x + 0.28, y + 0.24, cw - 0.5, 0.3, f"METHOD {i + 1}" + ("  ·  MAIN" if is_main else ""), size=12.5, color=BLUE if is_main else MUTED, bold=True)
    text(s, x + 0.28, y + 0.54, cw - 0.5, 0.8, head, size=21, bold=True, color=BLUE if is_main else INK, spacing=1.0)
    text(s, x + 0.28, y + 1.34, cw - 0.5, 0.76, how, size=17, color=INK2, anchor="m")
    box(s, x + 0.28, y + 2.2, cw - 0.56, 0.02, fill=BLUE if is_main else AXIS, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.28, y + 2.36, cw - 0.5, 0.3, verdict, size=13.5, color=vcol, bold=True)
    text(s, x + 0.28, y + 2.68, cw - 0.5, 0.58, why, size=17, color=INK)
callout(s, 0.6, 6.03, 12.13, 0.8, [[("Chosen for how the method works, ", {"bold": True}), ("not for the number it gives.", {})]], size=20)

s = new_slide(3, "No detectable lift: recipients were already ahead before any coupon",
              "Here is the result. Grey is the unweighted control group, far below the recipients. Orange is the same controls after weighting, "
              "and it tracks the recipients before the campaign. If coupons created sales, the blue line would lift away in the campaign weeks. "
              f"It does not. In numbers: in the eight weeks before the campaign, with no coupon sent, recipients were already {pc(CHK['est'])} ahead. "
              f"During the campaign they are {pc(DUR['est'])} ahead. The difference is {pc(NET['est'])}, with an interval from {pc(NET['lo'], 0)} to "
              f"{pc(NET['hi'], 0)}, so we cannot tell the coupon effect apart from zero. The sensitivity analyses in part four show the same pattern.")
picture(s, chart_lines(12.13, 3.5), 0.6, 2.3, 12.13)
callout(s, 0.6, 5.95, 12.13, 0.88, [[(f"Difference: {pc(NET['est'])}", {"bold": True}), (f"  (95% CI {pc(NET['lo'], 0)} to {pc(NET['hi'], 0)}).  ", {}),
                                     ("The interval includes zero: no detectable effect of the coupons.", {"bold": True})]], size=20)

# ================================================================ part 4
ipw = TK["Inverse probability weighting (ATT)"]
s = new_slide(4, "ANCOVA and propensity scores agree: the same gap before the campaign as during it",
              "Part four. We repeated the comparison with other methods, starting with the standard course methods. Hollow is the estimate before "
              "the campaign, where the truth is zero; filled is the campaign. ANCOVA and propensity score matching, stratification and covariate adjustment all land between zero and about three dollars, "
              "with the two dots close together. Read alone, ANCOVA would look significant; next to its placebo it does not. Inverse probability weighting fails: overlap is thin, and its weighted controls count for only about "
              f"{PSR['ess_iptw']:.0f} households.", title_size=30)
picture(s, chart_goto(8.0, 4.45), 0.6, 2.35, 8.0)
callout(s, 8.85, 2.45, 3.88, 1.95, [[("Read alone, ANCOVA looks significant. ", {"bold": True}), ("Its placebo shows the gap was there before the coupon.", {})]], size=19)
callout(s, 8.85, 4.6, 3.88, 2.1, [[("IPW breaks down: ", {"bold": True}),
                                   (f"its weighted controls count for only {PSR['ess_iptw']:.0f} households.", {})]], fill=ORANGE_SOFT, bar=ORANGE, size=19)

s = new_slide(4, "Machine-learning estimators tell the same story", sub="Meta-learners, double ML, the doubly robust learner and a causal forest, each with its placebo.", notes=(
              "Next, the machine-learning estimators: S, T and X learners, double machine learning, the doubly "
              "robust learner and a causal forest. Flexible models do not change the picture. Most estimates are a few dollars above zero in both windows; "
              f"the doubly robust learner is far off for the same overlap reason as inverse probability weighting. Across all {TK_N} methods, the campaign estimate "
              f"minus the placebo estimate lies between {usd(min(TK_DIFF))} and {usd(max(TK_DIFF))} a week. Only {TK_CLEAN} methods have a placebo within one dollar of zero. "
              "A flexible model cannot adjust for something the data do not measure."))
picture(s, chart_ml(8.0, 4.5), 0.6, 2.35, 8.0)
tile(s, 8.85, 2.45, 3.88, 2.0, "Campaign minus placebo", f"{usd(min(TK_DIFF))} to {usd(max(TK_DIFF))}", f"a week, across all {TK_N} methods", fill=BLUE_SOFT,
     value_size=30, label_size=17)
tile(s, 8.85, 4.65, 3.88, 2.05, "Placebo within $1 of zero", f"{TK_CLEAN} of {TK_N}", "methods", value_size=40, label_size=17)

s = new_slide(4, "Validation: other samples, controls and refutation tests do not change the picture",
              "We validated the result in two ways. On the left, the main estimator under other choices: the original history, the later cohorts only, a different "
              "eligibility cut-off, later recipients as the only controls, nine cohorts instead of five, and spending without fuel. Every interval includes zero, "
              "and each campaign estimate sits next to its check-window estimate. On the right, three refutation tests from DoWhy on the regression estimate. "
              "Shuffling who was treated makes the effect vanish, as it should. Adding a random common cause, or re-estimating on random 80 percent subsets, "
              "leaves the estimate unchanged.", title_size=30)
picture(s, chart_robust(7.7, 4.5), 0.6, 2.35, 7.7)
text(s, 8.6, 2.4, 4.13, 0.4, "Refutation tests (DoWhy)", size=18, bold=True, color=INK2)
ref_text = [("Shuffle who was treated", "vanishes"), ("Add a random common cause", "unchanged"), ("Random 80% subsets", "unchanged")]
for i, ((head, verdict), r_) in enumerate(zip(ref_text, REF)):
    y = 2.9 + i * 1.3
    box(s, 8.6, y, 4.13, 1.16, fill=WASH)
    text(s, 8.85, y, 3.7, 1.16, [[(head, {"bold": True, "size": 18})],
                                 [(f"{usd(r_['original_estimate'], 2)} → {usd(r_['new_estimate'], 2)}", {"size": 17, "color": INK2}),
                                  (f"   {verdict}", {"size": 17, "color": GREEN, "bold": True})]], anchor="m", after=3)

anc = DES["ANCOVA on pre-campaign measures"]
s = new_slide(4, "Limitations, and the experiment that would settle the question",
              f"Three limitations. First, unmeasured confounding remains: the {pc(CHK['est'])} gap before any coupon shows our adjustment is not complete. "
              f"Second, power is low: with about a thousand recipients we could only detect a lift of about {R['power']['mde_pct']:.0f} percent or more, and a realistic "
              "coupon effect is much smaller. Third, the result is for first-time recipients of one campaign type at one retailer. What would settle the question "
              f"is a randomized holdout: mail a random part of the eligible households and hold out the rest. To detect a one percent lift, that needs about "
              f"{round(P1, -3):,} households per group, or about {round(anc['per group, 1% lift'], -3):,} if the analysis adjusts for pre-campaign spending.")
for i, (head, body) in enumerate([
        ("Unmeasured confounding remains", f"A {pc(CHK['est'])} gap before any coupon is sent"),
        ("Low power", f"Only a lift above about {R['power']['mde_pct']:.0f}% could be detected"),
        ("Narrow scope", "First-time recipients of one campaign type, one retailer")]):
    numbered(s, 0.6, 2.4 + i * 1.5, 6.3, 1.36, i + 1, head, body, head_size=20, body_size=17)
box(s, 7.25, 2.4, 5.48, 4.36, fill=BLUE_SOFT)
text(s, 7.55, 2.8, 4.9, 0.4, "Randomized holdout experiment", size=18, bold=True, color=INK2)
text(s, 7.55, 3.25, 4.9, 1.1, f"{round(P1, -3):,}", size=62, bold=True, color=BLUE)
text(s, 7.55, 4.38, 4.9, 0.8, "households per group to detect a 1% lift", size=20)
box(s, 7.55, 5.3, 4.88, 0.03, fill=AXIS, shape=MSO_SHAPE.RECTANGLE)
text(s, 7.55, 5.45, 4.9, 1.0, [[(f"{round(anc['per group, 1% lift'], -3):,}", {"bold": True, "size": 24})],
                               [("with ANCOVA on pre-campaign spending", {"size": 18, "color": INK2})]], anchor="m", after=2)

s = new_slide(4, "Conclusion: no evidence that the campaigns raised spending",
              f"To conclude. We find no detectable effect of a first coupon campaign on weekly spending: {pc(NET['est'])} beyond the gap that was already there, with "
              "an interval that includes zero. The redemption data point the same way: "
              f"{100 * FUN['share_never_redeemed']:.0f} percent of mailed households never redeemed a coupon, and {100 * HAB['same_subcat_redeemed']:.0f} percent of redeemed "
              "coupons were for product types the household had bought before. On methods, our advice is: build a placebo window into the design first, use balancing "
              "weights with regression as the main estimator, and report every estimate next to its placebo. A randomized holdout is the next step.")
tw = (12.13 - 2 * 0.25) / 3
tile(s, 0.6, 2.35, tw, 2.15, "Effect beyond the earlier gap", pc(NET["est"]), ci(NET["lo"], NET["hi"]), fill=BLUE_SOFT, value_color=BLUE, value_size=50, label_size=17,
     sub_size=16)
tile(s, 0.6 + tw + 0.25, 2.35, tw, 2.15, "Mailed households", f"{100 * FUN['share_never_redeemed']:.0f}%", "never redeemed a coupon", value_size=50, label_size=17, sub_size=16)
tile(s, 0.6 + 2 * (tw + 0.25), 2.35, tw, 2.15, "Redemptions", f"{100 * HAB['same_subcat_redeemed']:.0f}%", "on product types bought before", value_size=50, label_size=17,
     sub_size=16)
text(s, 0.6, 4.75, 12.1, 0.4, "Go-to methods", size=18, bold=True, color=INK2)
for i, (head, body) in enumerate([("Placebo first", "Test the design where the effect must be zero"),
                                  ("Doubly robust", "Balancing weights plus regression"),
                                  ("Both windows", "Report campaign next to placebo")]):
    numbered(s, 0.6 + i * (tw + 0.25), 5.2, tw, 1.5, i + 1, head, body, head_size=19, body_size=16)
