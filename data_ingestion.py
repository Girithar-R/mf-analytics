import re
from pathlib import Path

import pandas as pd

# =====================================================================
# STEP 3: Load all CSVs, print shape / dtypes / head / nulls / duplicates
# =====================================================================
RAW = Path("data/raw")
datasets = {}

for f in sorted(RAW.glob("*.csv")):
    df = pd.read_csv(f)
    datasets[f.stem] = df
    print(f"\n{'=' * 70}\n{f.name}\n{'=' * 70}")
    print("Shape:", df.shape)
    print("\nDtypes:\n", df.dtypes)
    print("\nHead:\n", df.head())
    nulls = df.isnull().sum()
    print("\nNulls:\n", nulls[nulls > 0])
    print("Duplicate rows:", df.duplicated().sum())

print(f"\nLoaded {len(datasets)} datasets: {list(datasets)}")

# =====================================================================
# STEP 6 + 7: Fund master exploration and AMFI code validation
# =====================================================================

# ---- CONFIG: leave as None to auto-detect, or set to override ----
FUND_MASTER_NAME = None   # e.g. "01_fund_master" (file name without .csv)
NAV_HISTORY_NAME = None   # e.g. "02_nav_history"
CODE_COL_MASTER = None    # e.g. "amfi_code"
CODE_COL_NAV = None       # e.g. "amfi_code"
# ------------------------------------------------------------------

report = []


def log(text=""):
    print(text)
    report.append(text)


def find_dataset(keywords, exclude=None):
    for name in datasets:
        low = name.lower()
        if all(k in low for k in keywords) and not (exclude and re.search(exclude, low)):
            return name
    return None


def find_col(df, keyword_sets):
    for kws in keyword_sets:
        for c in df.columns:
            if all(k in c.lower() for k in kws):
                return c
    return None


def clean_code(series):
    return series.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)


master_name = FUND_MASTER_NAME or find_dataset(["master"])
nav_name = (NAV_HISTORY_NAME
            or find_dataset(["nav", "history"])
            or find_dataset(["nav"], exclude=r"^nav_\d+$"))

print("\n" + "#" * 70)
print("Detected fund master file:", master_name)
print("Detected NAV history file:", nav_name)
print("#" * 70)

if master_name is None or nav_name is None:
    raise SystemExit("Could not detect files. Set FUND_MASTER_NAME / NAV_HISTORY_NAME in the CONFIG block.")

fm = datasets[master_name].copy()
nav = datasets[nav_name].copy()

code_fm = CODE_COL_MASTER or find_col(fm, [["scheme", "code"], ["amfi"], ["code"]])
code_nav = CODE_COL_NAV or find_col(nav, [["scheme", "code"], ["amfi"], ["code"]])
print("Code column in master:", code_fm, "| in NAV history:", code_nav)
if code_fm is None or code_nav is None:
    raise SystemExit("Could not detect code columns. Set CODE_COL_MASTER / CODE_COL_NAV in the CONFIG block.")

# ---------------------------------------------------------------------
# STEP 6: Explore fund master
# ---------------------------------------------------------------------
log("# Day 1 Data Quality Summary\n")
log("## 1. Files loaded\n")
for name, d in datasets.items():
    log(f"- {name}: {d.shape[0]} rows x {d.shape[1]} cols | "
        f"nulls: {int(d.isnull().sum().sum())} | duplicate rows: {int(d.duplicated().sum())}")

log("\n## 2. Fund master exploration\n")
log(f"Columns: {list(fm.columns)}\n")

keywords = ["house", "amc", "category", "type", "risk", "plan", "option", "benchmark"]
explore_cols = [c for c in fm.columns
                if any(k in c.lower() for k in keywords) or fm[c].nunique() <= 25]

for c in explore_cols:
    log(f"\n### {c}: {fm[c].nunique(dropna=True)} unique values")
    log(fm[c].value_counts(dropna=False).head(40).to_string())

# Whitespace / casing inconsistencies in text columns
log("\n### Text consistency checks")
found_text_issue = False
for c in fm.columns:
    if pd.api.types.is_numeric_dtype(fm[c]):
        continue
    s = fm[c].dropna().astype(str)
    stripped = s.str.strip()
    ws = int((s != stripped).sum())
    case_variants = stripped.str.lower().nunique() < stripped.nunique()
    if ws or case_variants:
        found_text_issue = True
        log(f"- {c}: {ws} values with extra spaces | casing variants: {case_variants}")
if not found_text_issue:
    log("- No whitespace or casing issues found in text columns.")

# AMFI code structure
log("\n### AMFI scheme code structure (master)")
codes = clean_code(fm[code_fm])
log(f"- Total rows: {len(codes)} | unique codes: {codes.nunique()} | duplicates: {int(codes.duplicated().sum())}")
log(f"- Nulls: {int(fm[code_fm].isnull().sum())} | original dtype: {fm[code_fm].dtype}")
log(f"- Code length distribution: {codes.str.len().value_counts().to_dict()}")
non_numeric = codes[~codes.str.fullmatch(r"\d+")]
log(f"- Non-numeric codes: {len(non_numeric)} {non_numeric.head(10).tolist()}")
if len(non_numeric) < len(codes):
    numeric = pd.to_numeric(codes, errors="coerce").dropna()
    log(f"- Numeric range: {int(numeric.min())} to {int(numeric.max())}")

name_col = find_col(fm, [["scheme", "name"], ["fund", "name"], ["name"]])
if name_col:
    names = fm[name_col].astype(str)
    log(f"- Names containing 'Direct': {int(names.str.contains('Direct', case=False).sum())} | "
        f"'Regular': {int(names.str.contains('Regular', case=False).sum())} | "
        f"'Growth': {int(names.str.contains('Growth', case=False).sum())} | "
        f"'IDCW/Dividend': {int(names.str.contains('IDCW|Dividend', case=False).sum())}")

# ---------------------------------------------------------------------
# STEP 7: Validate AMFI codes
# ---------------------------------------------------------------------
log("\n## 3. AMFI code validation\n")
fm_codes = set(clean_code(fm[code_fm]))
nav_codes = set(clean_code(nav[code_nav]))

missing_in_nav = sorted(fm_codes - nav_codes)
missing_in_master = sorted(nav_codes - fm_codes)

log(f"- Unique codes in fund_master: {len(fm_codes)}")
log(f"- Unique codes in nav_history: {len(nav_codes)}")
log(f"- Master codes MISSING from nav_history: {len(missing_in_nav)}")
if missing_in_nav:
    log(f"  List: {missing_in_nav[:50]}{' ...' if len(missing_in_nav) > 50 else ''}")
log(f"- NAV codes NOT in fund_master (orphans): {len(missing_in_master)}")
if missing_in_master:
    log(f"  List: {missing_in_master[:50]}{' ...' if len(missing_in_master) > 50 else ''}")
log("- Result: " + ("PASS, every master code exists in nav_history"
                     if not missing_in_nav else "FAIL, see missing codes above"))

# ---------------------------------------------------------------------
# NAV history quality
# ---------------------------------------------------------------------
log("\n## 4. NAV history quality\n")
log(f"Columns: {list(nav.columns)}")
date_col = find_col(nav, [["date"]])
nav_val_col = find_col(nav, [["nav"]])
if date_col:
    # Dates in the provided CSVs are ISO format (YYYY-MM-DD)
    parsed = pd.to_datetime(nav[date_col], format="%Y-%m-%d", errors="coerce")
    log(f"- Date column '{date_col}': unparseable dates = {int(parsed.isnull().sum())} | "
        f"range {parsed.min().date()} to {parsed.max().date()}")
    dup = int(nav.assign(_c=clean_code(nav[code_nav]), _d=parsed).duplicated(["_c", "_d"]).sum())
    log(f"- Duplicate (code, date) pairs: {dup}")
if nav_val_col and nav_val_col != code_nav:
    vals = pd.to_numeric(nav[nav_val_col], errors="coerce")
    log(f"- NAV column '{nav_val_col}': non-numeric/null = {int(vals.isnull().sum())} | "
        f"zero or negative = {int((vals <= 0).sum())} | min {vals.min()} | max {vals.max()}")
per_code = nav.groupby(clean_code(nav[code_nav])).size()
log(f"- Rows per scheme: min {per_code.min()} | median {int(per_code.median())} | max {per_code.max()}")
log(f"- Schemes with fewer than 250 rows (<~1 year): {int((per_code < 250).sum())}")

# ---------------------------------------------------------------------
# API-fetched NAV files (separate real-world source, NOT joinable by code)
# ---------------------------------------------------------------------
log("\n## 5. Live API fetch results\n")
api_files = sorted(p for p in RAW.glob("nav_*.csv") if re.fullmatch(r"nav_\d+", p.stem))
if not api_files:
    log("- No API files found. Run live_nav_fetch.py first.")
for p in api_files:
    d = pd.read_csv(p, parse_dates=["date"])
    code = p.stem.split("_")[1]
    master_name_for_code = fm.loc[clean_code(fm[code_fm]) == code, "scheme_name"]
    csv_name = master_name_for_code.iloc[0] if len(master_name_for_code) else "not in CSV"
    log(f"- {code} | API: {d['scheme_name'].iloc[0]} | {len(d)} rows | "
        f"{d['date'].min().date()} to {d['date'].max().date()} | CSV name for same code: {csv_name}")

# ---------------------------------------------------------------------
# Cross-file checks
# ---------------------------------------------------------------------
log("\n## 5b. Cross-file checks\n")
for key in ["investor_transactions", "portfolio_holdings", "scheme_performance"]:
    d = datasets[find_dataset([key])]
    c = find_col(d, [["amfi"]])
    s = set(clean_code(d[c]))
    bad = sorted(s - fm_codes)
    log(f"- {key}: {len(s)} unique codes | not in fund_master: {len(bad)} {bad[:20]}")

hold = datasets[find_dataset(["portfolio_holdings"])]
w = hold.groupby("amfi_code")["weight_pct"].sum().round(2)
log(f"- Holdings: {hold['amfi_code'].nunique()} funds | weight sum per fund: min {w.min()}, max {w.max()}")

plan_flag = fm["plan"].eq("Direct")
name_flag = fm["scheme_name"].str.contains("Direct", case=False)
mism = fm[plan_flag != name_flag][[code_fm, "scheme_name", "plan"]]
log(f"- Plan vs scheme_name mismatches: {len(mism)}")
log(mism.to_string(index=False) if len(mism) else "  none")

# ---------------------------------------------------------------------
# Open issues
# ---------------------------------------------------------------------
log("\n## 6. Open issues for Day 2\n")
log("- API scheme codes in the brief did not match real funds; corrected via mfapi search (Bluechip/Top 100 renamed to Large Cap).")
log("- CSV amfi_code values collide with real AMFI codes for different funds (e.g. 119598, 119551), so CSV and API data must not be joined by code.")
log("- sub_category has both 'Index' and 'Index/ETF'; standardise.")
log("- Fund house names are inconsistent across files (e.g. 'ICICI Prudential MF' vs 'HDFC Mutual Fund'); standardise.")
log("- All date columns are read as strings; convert to datetime in Day 2.")
log("- Plan column vs scheme_name mismatch (see section 5b).")
log("- Portfolio holdings prices and weights look synthetic or inconsistent; verify before analysis.")
log("- yoy_growth_pct is null for the first 12 months by design.")

Path("reports").mkdir(exist_ok=True)
Path("reports/day1_data_quality.md").write_text("\n".join(report), encoding="utf-8")
print("\nSaved reports/day1_data_quality.md")