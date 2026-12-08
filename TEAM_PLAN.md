# Team plan

> Numbers in this file are from the primary specification (`clean_history`, history from week 17), rerun on 2026-12-06.

How the four of us split the talk, the further research and the Q&A. Each person owns one part of the story, together with the notebook sections behind it.

The talk is about 12 minutes. The deck is `deliverables/Do Coupons Create Sales - 12-minute deck.pptx` (17 slides, speaker notes on every slide). It is built by `deliverables/slides_v2/build_deck.py`; change the wording in `slides_content.py` and rebuild instead of typing numbers into PowerPoint.

## Who owns what

| Part | Presenter | Slides | Notebook sections | Speaking time |
|---|---|---|---|---|
| **1. Problem and data**: the question, why there is no randomization, how the cohorts were selected, how selection bias is addressed | Jenny | cover, 1 to 4 | 2 to 4, 3A, 4.5, 4.6, 6A | about 3 min |
| **2. Variables, assumptions and the causal graph** | Kaitlyn | 5 to 7 | 5, 6.1, 6.2, Appendix A | about 2.5 min |
| **3. Main design and main results**: adjusted change comparison with a check window, what each window is for, the four estimators (doubly robust is the main one), the main result | Steven | 8 to 11 | 6.3, 7 | 2.5 to 3 min |
| **4. Other methods, validation, limitations and conclusion**: ANCOVA and propensity scores, machine-learning estimators, sensitivity analyses | Victor | 12 to 16 | 8 to 15, Appendices B and C | 3.5 to 4 min |

The speaker notes add up to about 1,550 words, which is about 12 minutes at a normal pace.

What each part hands to the next:

- Part 1 gives Part 2 the population (1,033 first-time recipients in five cohorts, controls not yet mailed) and the reason adjustment is needed (selection on shopping frequency, regression to the mean).
- Part 2 gives Part 3 the adjustment set (pre-campaign history) and the assumption that will be tested (exchangeability).
- Part 3 gives Part 4 the pattern every later method is checked against: about the same gap in the check window as during the campaign.

## Before the talk

- Check every number on every slide against `outputs/results.json` (the build script reads them from there).
- Run two full rehearsals with a timer. The second one includes a mock Q&A.

## Q&A notes for Part 1

- What should the retailer do differently, and what does the project not show? See notebook Sections 15.3 and 15.4.
- Why first purchase by week 16? So that every household has a recorded history from week 17 on; weeks before a household entered the data are never counted as zero spending.

## Part 2. Identification

Further research:

- Draw a finer causal graph, with the pre-campaign windows as separate nodes, and rerun the DoWhy graph test. The simple one-window graph is rejected.
- Add a sensitivity analysis for unobserved confounding: how strong would a hidden confounder have to be to overturn the conclusion?

Q&A:

- Why not difference-in-differences? The course does not cover it, and a plain change-from-baseline comparison gives −3.4% because the selected households are at a high point (regression to the mean).
- Why is the backdoor adjustment credible here? The retailer selects on shopping history about four months ahead, and that history is observed.
- Spending in the check window still predicts who gets a campaign, and the main estimator reports +4.6% [−1.4%, +10.9%] there. Adjusting for the check window as well gives +3.4% [−2.8%, +10.5%] during the campaign.

## Part 3. Estimation

Further research:

- Rerun the machine-learning estimators with other random seeds and hyperparameters and report how much the estimates move.
- Build a separate Python 3.11 environment and try CausalML (uplift trees). It does not install on Python 3.13.

Q&A:

- A null result is not proof of no effect. This data can only detect a lift of about 11% or more; the campaign estimate is +6.4% [−1.3%, +15.1%], and campaign minus check window is +1.8% [−5.2%, +9.1%].
- Why did the headline move from +1% to +6%? The primary specification now measures history from week 17 only. The original history (from week 1) is a mandatory sensitivity analysis and still gives +1.3% [−7.6%, +11.3%]. In both, the campaign estimate is about the same as the check-window estimate.
- Why subtract the check window? The +1.8% assumes the gap seen before the campaign would have stayed the same size. If it was shrinking, the subtraction over-corrects. Adjusting for the check window directly does not need that assumption and gives +3.4% [−2.8%, +10.5%]. Every version includes zero.
- What do the 15 methods agree on? Not on the level: only 2 are within $1 of zero in the 8 weeks before the campaign, where the true effect is zero. They agree that the gap is the same before and during the campaign: campaign minus placebo is between −$0.5 and +$1.7 a week for every method.

## Part 4. Other methods, mechanism and experiment design

Further research:

- Split the effect by product category and look for a category that responds.
- Work out the economics: discount cost against the incremental margin the interval allows.
- Deal with the pre-trend in the TypeB/C share analysis, or drop that analysis.
- Trim extreme propensity scores, then rerun weighting and matching, and see whether they pass the placebo test.

Q&A:

- Why is "customers who used a coupon spent more" a mistake? Redemption is a collider: households that shop more in a given week both redeem more and spend more.
- How large would the experiment have to be? About 72,000 households per group for a 1% lift, or about 56,000 with blocking and ANCOVA; a 2% lift with a 10% holdout needs about 78,000 in total.
- ANCOVA's campaign interval excludes zero. Is that an effect? No: its placebo, where the true effect is zero, is about as large. Four of the fifteen methods would look significant if read without their placebo.
- Why does propensity-score weighting fail? Overlap is thin: the weighted controls count for about 70 households, and the method misses the placebo by about $23.
- The instrumental-variable and g-formula results are illustrations. Their intervals are very wide.

## Stages

1. Everyone reads their notebook sections until they can explain them without notes.
2. Further research is done in parallel. Results go into the notebook first.
3. Freeze the numbers, then rebuild the deck.
4. Two rehearsals. The second one includes a mock Q&A.

## Working rules

- The notebook is the source of truth. Change the analysis there, rerun it, then rebuild the report (`report/build_report.py`) and the deck (`deliverables/slides_v2/build_deck.py --export`).
- Everything in the repository is written in English.
- The raw data stays out of git.
