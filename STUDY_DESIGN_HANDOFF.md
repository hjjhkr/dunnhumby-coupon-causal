# Study design revision: teammate handoff

**Status (2026-12-06).** The study-design part of `coupon_causal_analysis.ipynb` (the research-question cell, Sections 3A, 4.5, 4.6 and 6A) has been revised and executed.

> **Rerun (2026-12-06, main estimation):** Sections 7–15, Appendices A–C, `outputs/results.json` and the web report now use the approved primary specification (`clean_history`, all five cohorts) through `estimate(design_setups("clean_history"), ...)`. `STK` and the cohorts 60 / 73 / 85 subset are reported next to it as the two mandatory sensitivity analyses (notebook Section 7.5, `outputs/tables/main_sensitivity.csv`).
>
> | Doubly robust, % of baseline weekly spending | Check window | During the campaign | Campaign minus check |
> |---|---|---|---|
> | Primary: `clean_history`, five cohorts | +4.6% [−1.4%, +10.9%] | +6.4% [−1.3%, +15.1%] | +1.8% [−5.2%, +9.1%] |
> | `STK`, five cohorts | +2.7% [−4.5%, +11.7%] | +1.3% [−7.6%, +11.3%] | −1.5% [−9.4%, +7.8%] |
> | `clean_history`, cohorts 60 / 73 / 85 | +3.2% [−7.8%, +14.2%] | +3.4% [−10.7%, +18.5%] | +0.3% [−12.8%, +13.2%] |
>
> Intervals are household-level bootstrap intervals (1,000 draws). The Section 8 pooled models use cohort-interacted features (`adjustment_matrix`): each cohort's own measures, standardized within the cohort, zero on other cohorts' rows. No unavailable history is zero-filled.

The estimators of Section 6 are unchanged. The earlier 30-slide deck still carries original-baseline numbers.

## 1. Design

| Element | Definition |
|---|---|
| Business question | Do personalized coupon campaigns create incremental household spending, or subsidize purchases that would have happened anyway? This is about sales, not profit. |
| Eligibility (baseline) | First observed purchase by **week 16**. Week 18 is a sensitivity analysis. The first observed purchase is **only a coverage proxy** for when a household's records begin, not a verified enrollment date. |
| Treatment `T` | The household's first campaign of any type is the cohort's TypeA campaign: week 33 → campaign 26, 47 → 30, 60 → 8, 73 → 13, 85 → 18. Treatment is assignment, not redemption. |
| Control | Eligible, with no campaign of any type through week g+12 (never treated, or first treated later) |
| What the contrast means | Starting a personalized TypeA campaign, followed by whatever marketing the retailer actually sent next, versus staying campaign-free during follow-up. It is not the effect of a single mailing. Treated households with further campaigns are kept. |
| Estimand | ATT per cohort, pooled with weights equal to the number of treated households. Report it in $/week and as % of the treated baseline. |
| Windows (event week 0 = campaign start) | History up to week g−9 (`recent_history`: g−1). Baseline window g−16..g−9 (`y_base`). **Check window** g−8..g−1 (`y_check`, placebo diagnostic). **Primary outcome** weeks 0–6 (`y_during`). Secondary outcome weeks 7–12 (`y_after`). |
| Households that stop purchasing | Kept as observed. Their zeros may mean leaving the retailer or leaving the data. This is reported as an uncertainty, not resolved by exclusion. |

Verified counts: 2,500 households → 2,269 eligible → 1,033 treated (332 / 113 / 420 / 82 / 86), plus 6,126 control rows = 7,159 rows from 2,194 households. The 832 never-treated households appear in all five cohorts, so **uncertainty must be clustered by household**. `estimate(..., boot=...)` already resamples households.

### Behavior, coverage and observed features are three different things

| Concept | What it is | In the data |
|---|---|---|
| Actual shopping behavior | What the household really bought, at this retailer or elsewhere | Never observed directly. Before a household's records begin, it is completely unknown. |
| Recording coverage | Whether the household's purchases were being recorded | Approximated by `hh.first_seen` (start) and `hh.last_seen` (last purchase). Neither is a verified enrollment or exit date. |
| Observed history features | Mean weekly spending, trips and share of active weeks in 8-week blocks (`spend/trips/active_b*`) | In `STK`, weeks before a household's first purchase count as 0. In the alternative datasets those weeks are never used (missing, not 0). |

## 2. Approved specifications

| Role | Spec | Notes |
|---|---|---|
| **Primary** | `clean_history`, all five cohorts | History only from weeks every eligible household has on record (17+). The check window stays outside the adjustment set. It adjusts for **less** early history in cohorts 33 and 47. |
| **Mandatory sensitivity** | `STK`, all five cohorts | The original baseline. Adds weeks 1–16, which predict assignment for cohorts 33/47 but mix shopping with recording coverage. |
| **Mandatory sensitivity** | `clean_history`, cohorts 60/73/85 only | The two specs nearly coincide here and all history is post-ramp-up. **This changes the target population** to the 588 treated households of those cohorts (out of 1,033), so it estimates a different ATT, not a corrected primary estimate. |
| Sensitivity | `clean_history_elig18` | Week-18 eligibility (7,883 rows, 1,108 treated). Unrecorded weeks of week-17/18 entrants are missing. |
| Sensitivity | `never_controls` | Same features as the primary, never-treated controls only (control-rule check) |
| Sensitivity | `recent_history` | Adds the check window to the adjustment set, so no placebo diagnostic is possible |

Do not choose or reorder specifications by their campaign-period estimates.

## 3. Exact calls (all defined in the notebook; nothing needs rebuilding)

Each call below was run and checked against the notebook state after Section 6.

```python
# Primary and sensitivity setups, in prepare() format -> work directly with estimate(), window_effect(), base_level()
primary   = design_setups("clean_history")
stk       = design_setups("STK")                       # identical to prepare(SPEND, cohort, COHORTS)
later     = [s for s in design_setups("clean_history") if s["g"] in (60, 73, 85)]
elig18    = design_setups("clean_history_elig18")
never     = design_setups("never_controls")
recent    = design_setups("recent_history")

res = estimate(primary, "dr", boot=BOOT)                # methods: "did", "ra", "eb", "dr"
window_effect(res, 0, 6)     # primary outcome window
window_effect(res, 7, 12)    # secondary outcome window
window_effect(res, -8, -1)   # check window (placebo diagnostic; not valid for recent_history)
base_level(primary)          # treated baseline level, for % effects

# Other outcomes: pass a full household x week panel
design_setups("clean_history", Y=DESIGN_PANELS["trips"])    # or DESIGN_PANELS["active"]

# Row-level tables (one row per household x cohort) for regression, DoWhy, learners
d = design_stack("clean_history")                       # also "STK", "recent_history", "never_controls", "clean_history_elig18"
X_g = d.loc[d.cohort == g, design_features("clean_history", g)]   # cohort-specific adjustment set, never NaN
```

Setup sizes (cohort: features / treated / controls):

| Spec | 33 | 47 | 60 | 73 | 85 |
|---|---|---|---|---|---|
| `clean_history` | 3 / 332 / 1,862 | 9 / 113 / 1,522 | 12 / 420 / 1,051 | 12 / 82 / 859 | 12 / 86 / 832 |
| `STK` | 9 / 332 / 1,862 | 12 / 113 / 1,522 | 12 / 420 / 1,051 | 12 / 82 / 859 | 12 / 86 / 832 |
| `clean_history_elig18` | 3 / 332 / 2,069 | 9 / 113 / 1,692 | 12 / 474 / 1,162 | 12 / 97 / 942 | 12 / 92 / 910 |
| `never_controls` | 3 / 332 / 832 | 9 / 113 / 832 | 12 / 420 / 832 | 12 / 82 / 832 | 12 / 86 / 832 |
| `recent_history` | 6 / 332 / 1,862 | 12 / 113 / 1,522 | 12 / 420 / 1,051 | 12 / 82 / 859 | 12 / 86 / 832 |

### Cohort-specific adjustment features (week ranges of blocks b0, b1, b2, b3)

Each block contributes three features: `spend_bj` (mean weekly $), `trips_bj` (mean weekly trips) and `active_bj` (share of weeks with a trip). "—" means the block does not exist for that cohort and is not used.

| Spec | Week 33 | Week 47 | Week 60 | Week 73 | Week 85 |
|---|---|---|---|---|---|
| `clean_history`, `never_controls`, `clean_history_elig18` | 17–24, —, —, — | 31–38, 23–30, 17–22, — | 44–51, 36–43, 28–35, 17–27 | 57–64, 49–56, 41–48, 17–40 | 69–76, 61–68, 53–60, 17–52 |
| `STK` | 17–24, 9–16, 1–8, — (stored as 0; `design_features` drops it) | 31–38, 23–30, 15–22, 1–14 | 44–51, 36–43, 28–35, 1–27 | 57–64, 49–56, 41–48, 1–40 | 69–76, 61–68, 53–60, 1–52 |
| `recent_history` | 25–32, 17–24, —, — | 39–46, 31–38, 23–30, 17–22 | 52–59, 44–51, 36–43, 17–35 | 65–72, 57–64, 49–56, 17–48 | 77–84, 69–76, 61–68, 17–60 |

In `clean_history`, the week-33 cohort's only block (weeks 17–24) is the same as its baseline window.

### Never put these in the adjustment set (`DESIGN_NOT_FOR_ADJUSTMENT`)

- **Timing and exposure:** `first_campaign_week`, `extra_campaign_wk0_6`, `extra_campaign_wk0_12`.
- **Coverage end:** `last_seen_before_wk12`.
- **Outcomes:** `y_check`, `y_during`, `y_after`, `trips_during`, `active_during`.
- **`y_base`:** may serve as the baseline of change outcomes, as `one_cohort()` already does, but must not be an extra covariate.
- **Also excluded:** redemption variables, and campaign timing beyond cohort fixed effects.

## 4. Validated diagnostics (Sections 4.6 and 6A)

**Assignment prediction.** Among campaign-naive households at each cohort start, with the window chosen on training data only, held-out AUC for cohorts 33 / 47 / 60 / 73 / 85 is 0.74 / 0.67 / 0.93 / 0.90 / 0.95. For cohorts 33 and 47, the windows that predicted assignment best in the exploratory search (weeks 6–14 and 4–12) lie in the ramp-up, where shopping and coverage cannot be separated. These are predictive associations, not the retailer's rule or decision date.

**Regression to the mean (week 60).** Treated spending fell from $50.6 a week (weeks 36–43) to $46.2 (check window), −8.7%. All eligible controls rose 25%. Controls matched on activity in weeks 36–43 fell 2.3% (ESS 137). This is consistent with regression to the mean but does not prove it.

**Overlap.**
- *Definition.* Within each cohort and spec, a 5-fold cross-fitted logistic propensity model is fitted on log(1+x) of `design_features(spec, g)`. A control is **nearby** a treated household if their logit propensities differ by at most **0.2 × SD of the logit propensity** across all households in that cohort. A treated household has **inadequate support** if it has **fewer than 5** nearby controls.
- *Use.* This threshold is descriptive only. No trimming is done, so the target population is unchanged.

| | `STK` | `clean_history` | `recent_history` | `never_controls` |
|---|---|---|---|---|
| Propensity AUC (treated-weighted) | 0.94 | 0.86 | 0.87 | 0.95 |
| Treated with inadequate support | 2.3% | 0.2% | 0.2% | 4.5% (13% in wk 73) |
| Max \|SMD\| after entropy balancing | ≤ 0.05 | ≤ 0.05 | ≤ 0.05 | ≤ 0.05 |
| Entropy-balancing control ESS, wk 33/47/60/73/85 | 84/206/92/32/60 | 1045/619/96/34/59 | 988/603/101/42/57 | 86/49/25/25/59 |
| Check-window change SMD after entropy balancing, wk 33/47/60/73/85 | .03/.16/.08/−.05/−.15 | .12/.14/.11/−.05/−.14 | ≈ 0 (mechanical) | .36/.71/.18/.49/−.14 |

**How to read these diagnostics:**
1. **The specs differ in adjustment information, not just in ESS and placebo behavior.** Each spec balances only the features it contains.
2. **Better overlap and larger ESS do not mean better identification.** `clean_history`'s advantage in cohorts 33 and 47 comes from *removing* early history that predicts assignment. Removing a relevant confounder also makes groups look more alike.
3. **Check-window SMDs are descriptive placebo diagnostics.** They are point estimates without uncertainty. Differences of about 0.1 SD across specs may be noise, and no spec formally "passes" or "fails" a placebo test on these numbers. Formal placebo estimates need household-clustered CIs (Teammate 4).
4. **Propensity-odds weighting is unstable** for cohorts 60/73/85 in every spec: the top 10 controls carry 45–63% of the weight. Use entropy balancing or a doubly robust method, and report ESS.

## 5. Identification assumptions and limitations

- **Assumptions:** conditional exchangeability given observed history (stated for changes when using baseline-differenced outcomes), overlap, consistency, no interference, no anticipation.
- **Future-treatment selection.** Controls must stay untreated through g+12, which is information from after time zero. Households selected later may differ systematically, and the direction of bias is unknown. `never_controls` avoids this rule but gives a less similar group (larger check-window SMDs, lower ESS). The rule is a limitation, not a fix.
- **Possible anticipation.** If households changed behavior before week g (for example because of other retailer contact), both the check window and the baseline window are contaminated. The design cannot rule this out.
- **Coverage.** Early history (weeks 1–16) mixes shopping with recording coverage. `clean_history` omits it, which may leave confounding in cohorts 33/47. `STK` includes it with coverage zeros.
- **Contamination.** Treated households with another campaign starting in weeks 0–6: 90 of 1,033. In weeks 0–12: 50 / 36 / 128 / 59 / 14 by cohort (week 73: mostly campaign 18 at g+12). All are kept, consistent with the estimand.
- **Attrition and coverage end.** In week 85, 269 of 832 controls (32%) versus 12 of 86 treated (14%) stop purchasing before week 97. 89 of those controls stopped before week 85.
- **Small cohorts.** Cohorts 47, 73 and 85 have 82–113 treated households, and the control ESS can be as low as 32–60.

## 6. Instructions per teammate

**Teammate 2: DAG, confounders, assumptions, DoWhy.**
- Draw these nodes separately:
  - T = first assignment at g;
  - Y = spending in weeks 0–6;
  - S = actual pre-campaign shopping;
  - C = recording coverage;
  - H = observed history features (H depends on S and C);
  - U = latent engagement (U → S, U → C?, U → T, U → Y);
  - F = later campaigns (post-treatment, do not adjust);
  - a selection node for "no campaign by g+12".
- State no anticipation as an assumption.
- For DoWhy, use `design_stack(spec)` with `design_features(spec, g)` per cohort, or cohort fixed effects plus explicit missing-block indicators. Never pass NaN or zero-filled blocks.
- The one-window graph is rejected (Section 5.3).

**Teammate 3: main estimation.**
- **Works unchanged:** `estimate(design_setups(spec), method, boot=BOOT)` with did / ra / eb / dr, plus `window_effect` and `base_level`.
- **Primary analysis:** `clean_history` with all five cohorts.
- **Mandatory sensitivity analyses:** `STK` and the cohorts 60/73/85 subset.
- **Needs adapting:** the Section 8 pooled models (ANCOVA, IPW, DoWhy, learners) use `STK[XCOLS]`. For `clean_history`, fit per cohort with `design_features`, or use cohort-interacted features with missing-block indicators.
- **Also:**
  - Cluster by household.
  - Report ESS.
  - Done: the text in Section 6 now uses the course framing in `AGENTS.md` (comparison of changes from baseline after backdoor adjustment).

**Teammate 4: robustness, placebo, limitations, conclusions.**
- Compute check-window placebo estimates with household-clustered CIs for `clean_history`, `STK`, `never_controls` and `clean_history_elig18`.
- For `recent_history`, use an earlier pseudo-campaign or report it without a placebo.
- Run every sensitivity analysis in Section 2. State that the cohorts 60/73/85 subset estimates a different ATT.
- Carry the limitations in Section 5 into the conclusions. Also note that a non-significant effect does not prove there is no effect, and that sales are not profit.

## 7. Figures for the presentation

These are in `outputs/figures/` and `outputs/figures/slides/`:

| Figure | Content |
|---|---|
| `01_ramp_up.png` | Coverage ramp-up (existing) |
| `03_naive_gap.png` | Pre-campaign spending gap (existing) |
| `design_rtm_week60.png` | Use instead of `05_mean_reversion.png` |
| `design_overlap.png` | Propensity overlap by spec |
| `design_balance.png` | Entropy-balancing balance plus check-window diagnostics |

Tables: `design_assignment_prediction.csv`, `design_population_audit.csv`, `design_eb_balance.csv`.

## 8. Study-design contribution: summary

**What was done**
- **Problem statement:** business question, treatment, outcome, ATT estimand, counterfactual, target-trial framing, and the design decisions.
- **Data checks:** panels reconciled to transactions; baseline counts reproduced exactly; first assignment checked across all 30 campaigns.
- **Audits:** eligibility cutoff (weeks 12/16/18/20), recording coverage, contamination, and coverage end (attrition).
- **Datasets:** four analysis datasets plus a week-18 sensitivity dataset, with missing history kept as missing.
- **Selection-bias diagnostics:** held-out assignment prediction, regression to the mean, propensity overlap, and entropy-balancing balance with check-window diagnostics.
- **Specification decision** (approved), with its documented trade-offs.

**What teammates can use directly**
- The functions `design_setups`, `design_stack`, `design_features`, `DESIGN_PANELS` and `DESIGN_NOT_FOR_ADJUSTMENT`.
- The audit tables in `outputs/tables/design_*.csv`.
- Three figures.
- This handoff.

**Still open**
- Done: Sections 7–15 rerun under the approved specification, with formal check-window (placebo) confidence intervals for every specification in Section 12.
- Updating the summary text and the PowerPoint after team approval.
