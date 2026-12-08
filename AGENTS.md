# Instructions for AI coding agents

This file is for AI assistants (Claude Code, Codex, Cursor and others) working in this repository. People can read it too; the README is the human-oriented overview.

The project: a Causal Modeling course project that estimates whether targeted coupon campaigns raised household spending, using dunnhumby's "The Complete Journey" data. The commented notebook `coupon_causal_analysis.ipynb` is the source of truth; the web report and the slides are built from what it writes to `outputs/`.

## 1. Get the raw data first

The raw data is **not in the repository** and must never be committed. It is about 800 MB, two files are larger than GitHub's 100 MB limit, and dunnhumby's terms do not allow redistributing it. Each collaborator fetches their own copy into `data/raw/`, which `.gitignore` excludes.

From the project root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\python.exe      macOS/Linux: .venv/bin/python
<venv-python> -m pip install -r requirements.txt
<venv-python> scripts/get_data.py
```

`scripts/get_data.py` downloads the Kaggle copy of the dataset (`frtgnn/dunnhumby-the-complete-journey`) with `kagglehub`, finds the CSV files in whatever folder layout the download has, copies them to `data/raw/`, and checks them. It exits with code 0 only when every file the analysis needs is in place with the right columns and row count.

If the Kaggle download fails (usually missing credentials):

1. Ask the user to do one of these. Do not create accounts, accept terms or enter credentials on their behalf.
   - Create a Kaggle API token at https://www.kaggle.com/settings and save it as `~/.kaggle/kaggle.json`, or set `KAGGLE_USERNAME` and `KAGGLE_KEY`; then run the script again.
   - Download the dataset zip in a browser from https://www.kaggle.com/datasets/frtgnn/dunnhumby-the-complete-journey, or from https://www.dunnhumby.com/source-files/ (a short form), and tell you where the file is.
2. Then run `<venv-python> scripts/get_data.py --from <path to the .zip or unpacked folder>`.

Other options:

- `--check` only checks what is already in `data/raw/`. Run it whenever you are unsure the data is complete.
- `--skip-unused` leaves out `causal_data.csv` (696 MB), which the analysis does not use.

### What `data/raw/` must contain

| File | Data rows | Used for |
|---|---:|---|
| `transaction_data.csv` | 2,595,732 | Weekly spending and trips (outcomes) |
| `campaign_table.csv` | 7,208 | Who received which campaign (treatment) |
| `campaign_desc.csv` | 30 | Campaign type and dates |
| `coupon.csv` | 124,548 | Products each coupon covers |
| `coupon_redempt.csv` | 2,318 | Redemptions |
| `product.csv` | 92,353 | Product categories |
| `hh_demographic.csv` | 801 | Read but not used in the main analysis |
| `causal_data.csv` | 36,786,524 | Not used (optional) |

The file names are lower case, directly in `data/raw/` with no subfolder. The exact headers and SHA-256 hashes of the reference copy are in `scripts/get_data.py`. A copy from another source may differ in line endings (so the hash differs) but must match in header and row count; the check script accepts that and says so.

## 2. Reproduce the results

Run the whole notebook from the project root (about 10 to 12 minutes, mostly bootstrap and machine-learning estimators):

```bash
<venv-python> -c "import nbformat; from nbclient import NotebookClient; p='coupon_causal_analysis.ipynb'; nb=nbformat.read(p, as_version=4); NotebookClient(nb, timeout=3600, kernel_name='python3', resources={'metadata': {'path': '.'}}).execute(); nbformat.write(nb, p)"
```

It writes `outputs/results.json`, `outputs/figures/` (each figure also in a slide version under `outputs/figures/slides/`) and `outputs/tables/`. Every number quoted in the report and slides comes from `outputs/results.json`. Random seeds are fixed, so a rerun on the same data reproduces the same numbers.

Then rebuild the web report:

```bash
<venv-python> report/build_report.py
```

Then export the notebook itself to HTML. The course submission is the slides plus this file:

```bash
<venv-python> -m nbconvert --to html coupon_causal_analysis.ipynb --output-dir deliverables
```

This writes `deliverables/coupon_causal_analysis.html` with every output and figure embedded. Export only after a full top-to-bottom run, so that the execution counts run from 1 without gaps. Formulas in that file are rendered by MathJax from a CDN, so they need a network connection; everything else reads offline.

`report/build_report.py` writes `deliverables/report.html`. If Google Chrome is installed at its default Windows path, the script also pre-renders every number and chart into that file, so it shows its content even where scripts are blocked (for example a chat app's file preview). Without Chrome the file still works in a browser.

## 3. Rules for changes

- Write everything in English: notebook text, code comments, chart labels, report, slides, README and commit messages.
- Change the analysis in the notebook, rerun it, then rebuild the report. Never edit numbers by hand in `deliverables/report.html` or in the slides; edit `report/template.html` or `deliverables/slides_v2/slides_content.py` and rebuild.
- Never commit anything under `data/`. Before committing, `git status` must show no CSV files from `data/raw/`.
- Keep the course framing: the main estimator is described as backdoor adjustment on pre-campaign shopping history with a placebo (check) window, not as difference-in-differences, because the course does not cover difference-in-differences.
- Keep the study design the team approved (`STUDY_DESIGN_HANDOFF.md`): the primary specification is `clean_history` (history from week 17 on, cohort-specific features, no zero-filling of weeks the data do not cover); `STK` (history from week 1) and the cohorts 60 / 73 / 85 subset are mandatory sensitivity analyses. Do not choose between specifications by comparing their campaign-period estimates.
- Report every campaign-window estimate next to its check-window (placebo) estimate and their difference. Under the primary specification recipients are already a few percent above their controls before any coupon is sent, so a campaign-window number quoted alone overstates the effect.
- Keep the honest caveats in place: the effect is not distinguishable from zero, the check window still predicts treatment and shows a gap of its own, and the simple one-window causal graph is rejected by the data.

## 4. Repository map

| Path | What it is |
|---|---|
| `coupon_causal_analysis.ipynb` | The analysis, commented step by step |
| `scripts/get_data.py` | Fetches and checks the raw data |
| `data/raw/` | The 8 raw CSV files (git-ignored, see section 1) |
| `outputs/` | Results, figures and tables written by the notebook |
| `report/template.html`, `report/build_report.py` | Web report template and build script |
| `report/fonts.css`, `report/make_fonts.py` | Embedded fonts for the standalone report |
| `deliverables/report.html` | The built web report (single self-contained file) |
| `deliverables/coupon_causal_analysis.html` | The notebook exported to HTML with all outputs: the file submitted with the slides |
| `deliverables/slides_v2/` | Source of the current 12-minute deck: `build_deck.py` and `slides_content.py`. `<venv-python> deliverables/slides_v2/build_deck.py --export` rebuilds the PowerPoint and, with PowerPoint installed, the HTML page of slide pictures. Every number comes from `outputs/results.json` |
| `deliverables/Do Coupons Create Sales - 12-minute deck.*` | The current deck as editable PowerPoint and as a single HTML page of slide pictures |
| `deliverables/slides/`, `deliverables/Do Coupons Create Sales - slides.*` | The earlier 30-slide deck. Its numbers are from the original baseline; do not quote them |
| `TEAM_PLAN.md` | How the four team members split the remaining work |
