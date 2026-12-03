"""Put the dunnhumby "The Complete Journey" raw data in data/raw/ and check it.

The data is not in the git repository: it is about 800 MB, two files are over GitHub's 100 MB limit,
and dunnhumby's terms do not allow redistributing it. Every collaborator fetches their own copy.

Usage (from the project root, with the project's Python):
    python scripts/get_data.py                  download from Kaggle, place the files, check them
    python scripts/get_data.py --from PATH      use a .zip or folder you downloaded yourself
    python scripts/get_data.py --check          only check what is already in data/raw/
    python scripts/get_data.py --skip-unused    leave out causal_data.csv (696 MB, not used by the analysis)

Exit code 0 means every file the analysis needs is in place with the expected columns and row count.
"""
import argparse
import hashlib
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
KAGGLE = "frtgnn/dunnhumby-the-complete-journey"

# Fingerprints of the copy the results in this repository were computed from.
# rows = data rows, header excluded. A different download source can change line endings and so the
# byte size and hash; the header and row count must still match.
FILES = {
    "transaction_data.csv": dict(rows=2595732, bytes=141742346, used=True,
                                 header="household_key,BASKET_ID,DAY,PRODUCT_ID,QUANTITY,SALES_VALUE,STORE_ID,RETAIL_DISC,TRANS_TIME,WEEK_NO,COUPON_DISC,COUPON_MATCH_DISC",
                                 sha256="3a685c0729cef664d634486189f774518b84f53cde7cbf701a5963238692b476"),
    "campaign_table.csv": dict(rows=7208, bytes=95874, used=True, header="DESCRIPTION,household_key,CAMPAIGN",
                               sha256="a716f88953c9ddf8847e191d862e8d022afd19cf7419f52cbe6dde950a121f21"),
    "campaign_desc.csv": dict(rows=30, bytes=540, used=True, header="DESCRIPTION,CAMPAIGN,START_DAY,END_DAY",
                              sha256="632535c6bcdd97b5681e84c2c0652ddc4eaca8a0f899a3bb37dae8dbdc089684"),
    "coupon.csv": dict(rows=124548, bytes=2822804, used=True, header="COUPON_UPC,PRODUCT_ID,CAMPAIGN",
                       sha256="718f4d466df8a54bbff45f340e0b601049721b0715503394a601bac3093c727d"),
    "coupon_redempt.csv": dict(rows=2318, bytes=54108, used=True, header="household_key,DAY,COUPON_UPC,CAMPAIGN",
                               sha256="70a98f3bfb28be0dd850f19c8d806d2a23e44014546651367b21538db6fba1f8"),
    "product.csv": dict(rows=92353, bytes=6429896, used=True,
                        header="PRODUCT_ID,MANUFACTURER,DEPARTMENT,BRAND,COMMODITY_DESC,SUB_COMMODITY_DESC,CURR_SIZE_OF_PRODUCT",
                        sha256="7ecbcec41e0f1e5a51b43a359965cc50dc5586a2b900a378b64032750fedc949"),
    "hh_demographic.csv": dict(rows=801, bytes=44349, used=True,
                               header="AGE_DESC,MARITAL_STATUS_CODE,INCOME_DESC,HOMEOWNER_DESC,HH_COMP_DESC,HOUSEHOLD_SIZE_DESC,KID_CATEGORY_DESC,household_key",
                               sha256="aeb10246d0c4f3d3433d1f441265b6c7e70b0926129b834a3b589517948b9f22"),
    "causal_data.csv": dict(rows=36786524, bytes=695858427, used=False, header="PRODUCT_ID,STORE_ID,WEEK_NO,display,mailer",
                            sha256="60ed7021fefc209c0caf36fcf95d1e93693775acfdac01fc9ee38273da88937a"),
}


def fingerprint(path):
    """Header line, number of data rows and sha256 of one CSV file."""
    h, newlines, last = hashlib.sha256(), 0, b""
    with open(path, "rb") as f:
        header = f.readline()
        h.update(header)
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
            newlines += chunk.count(b"\n")
            last = chunk[-1:]
    rows = newlines + (1 if last and last != b"\n" else 0)
    return header.decode("utf-8-sig").strip(), rows, h.hexdigest()


def check(skip_unused=False):
    """Check data/raw/ against FILES. Returns True when everything the analysis needs is right."""
    ok = True
    print(f"Checking {RAW}")
    for name, exp in FILES.items():
        p = RAW / name
        if not p.exists():
            print(f"  {'MISSING' if exp['used'] else 'absent '}  {name}" + ("" if exp["used"] else "  (not used by the analysis)"))
            ok = ok and not exp["used"]
            continue
        header, rows, sha = fingerprint(p)
        if sha == exp["sha256"]:
            print(f"  ok       {name}  {rows:,} rows, identical to the reference copy")
        elif header == exp["header"] and rows == exp["rows"]:
            print(f"  ok       {name}  {rows:,} rows, same columns and rows (bytes differ, e.g. line endings)")
        else:
            print(f"  WRONG    {name}  header or row count differs: {rows:,} rows, expected {exp['rows']:,}")
            if header != exp["header"]:
                print(f"           header: {header[:100]}")
            ok = ok and not exp["used"]
    print("All files the analysis needs are in place." if ok else "Data is not ready: fix the files marked MISSING or WRONG.")
    return ok


def place(src, skip_unused=False):
    """Copy the 8 CSV files from a folder or .zip (searched recursively) into data/raw/."""
    src = Path(src).expanduser().resolve()
    RAW.mkdir(parents=True, exist_ok=True)
    wanted = [n for n, e in FILES.items() if e["used"] or not skip_unused]
    with tempfile.TemporaryDirectory() as tmp:
        if src.is_file() and src.suffix.lower() == ".zip":
            print(f"Unzipping {src}")
            with zipfile.ZipFile(src) as z:
                for m in z.namelist():
                    if Path(m).name.lower() in wanted:
                        z.extract(m, tmp)
            src = Path(tmp)
        if not src.is_dir():
            sys.exit(f"Not a folder or .zip file: {src}")
        found = {p.name.lower(): p for p in src.rglob("*.csv")}
        for name in wanted:
            if name not in found:
                print(f"  not found in source: {name}")
                continue
            dst = RAW / name
            if dst.exists() and dst.stat().st_size == found[name].stat().st_size:
                print(f"  already in place: {name}")
                continue
            print(f"  copying {name}")
            shutil.copy2(found[name], dst)


def download():
    """Download the dataset from Kaggle with kagglehub and return the folder it landed in."""
    try:
        import kagglehub
    except ImportError:
        sys.exit("kagglehub is not installed. Run: python -m pip install kagglehub")
    print(f"Downloading {KAGGLE} from Kaggle (about 800 MB unpacked; this can take a few minutes)...")
    try:
        return kagglehub.dataset_download(KAGGLE)
    except Exception as e:  # missing or rejected credentials, network errors
        sys.exit(
            f"Kaggle download failed: {e}\n"
            "Fix one of these and run again:\n"
            "  - Kaggle credentials: create an API token at https://www.kaggle.com/settings and save it as\n"
            "    ~/.kaggle/kaggle.json, or set KAGGLE_USERNAME and KAGGLE_KEY.\n"
            f"  - Or download the zip in a browser from https://www.kaggle.com/datasets/{KAGGLE}\n"
            "    (or https://www.dunnhumby.com/source-files/) and run: python scripts/get_data.py --from <zip>")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", help="a .zip or folder that holds the CSV files")
    ap.add_argument("--check", action="store_true", help="only check data/raw/")
    ap.add_argument("--skip-unused", action="store_true", help="do not copy causal_data.csv (not used)")
    a = ap.parse_args()
    if not a.check:
        place(a.src or download(), a.skip_unused)
    sys.exit(0 if check(a.skip_unused) else 1)


if __name__ == "__main__":
    main()
