"""Workflow step: clean the UN SDG maternal mortality data.

Run from the project folder:  python scripts/clean_sdg.py

Input:  data/raw/sdg_maternal_mortality.json (raw API response saved by acquire_sdg.py)
Output: data/cleaned/sdg_maternal_mortality.csv, one row per country and year,
        with columns: iso3, country, year, mmr, mmr_lower, mmr_upper

Each step fixes an issue found in the quality assessment (reports/sdg_quality.txt).
"""
import json
from pathlib import Path

import pandas as pd

from country_codes import m49_to_iso3  # shared helper: pads "4" to "004", then M49 -> ISO3

PROJECT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT / "data" / "raw" / "sdg_maternal_mortality.json"
CLEAN_FILE = PROJECT / "data" / "cleaned" / "sdg_maternal_mortality.csv"

# 1. Load the records and flatten nested fields ("dimensions.Reporting Type", ...)
body = json.loads(RAW_FILE.read_text(encoding="utf-8"))
df = pd.json_normalize(body["data"])
for column in ["lowerBound", "upperBound"]:
    if column not in df.columns:
        df[column] = pd.NA
print(f"Raw records: {len(df)}")

# 2. Keep one comparable set of estimates. If the file mixes reporting types,
#    keep the global estimates (G), which use the same method for every country.
if "dimensions.Reporting Type" in df.columns:
    before = len(df)
    df = df[df["dimensions.Reporting Type"] == "G"].copy()
    print(f"Kept global estimates (Reporting Type G): {len(df)} of {before} rows")
    if df.empty:
        raise SystemExit("ERROR: no rows with Reporting Type G; check reports/sdg_quality.txt")

# 3. Country codes: M49 codes come without leading zeros ("4"), so pad them to
#    3 digits ("004") and convert to ISO3, the key shared with FAOSTAT and WDI.
df["iso3"] = df["geoAreaCode"].astype(str).map(m49_to_iso3)

# 4. Drop regions and aggregates (World, Sub-Saharan Africa, ...): they have no ISO3 code
n_dropped = df.loc[df["iso3"].isna(), "geoAreaName"].nunique()
df = df[df["iso3"].notna()].copy()
print(f"Dropped {n_dropped} regions/aggregates, kept {df['iso3'].nunique()} countries")

# 5. Years: stored as decimals (2015.0), so convert to whole numbers (2015)
df["year"] = pd.to_numeric(df["timePeriodStart"]).astype(int)

# 6. Values: stored as text, so convert to numbers. Anything that is not a number
#    becomes blank (NaN), not 0. Missing country-years stay absent: integrate.py
#    records how many years each 3-year window averages instead of filling gaps.
df["mmr"] = pd.to_numeric(df["value"], errors="coerce")
df["mmr_lower"] = pd.to_numeric(df["lowerBound"], errors="coerce")
df["mmr_upper"] = pd.to_numeric(df["upperBound"], errors="coerce")

# 7. Keep only the columns we need, with clear names, and save
clean = df.rename(columns={"geoAreaName": "country"})
clean = clean[["iso3", "country", "year", "mmr", "mmr_lower", "mmr_upper"]]
clean = clean.sort_values(["iso3", "year"])

# Quick checks that cleaning worked
assert not clean.duplicated(["iso3", "year"]).any(), "duplicate country-year rows"
assert (clean["mmr"].dropna() >= 0).all(), "negative maternal mortality ratio"

CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
clean.to_csv(CLEAN_FILE, index=False)
print(f"Saved {CLEAN_FILE.relative_to(PROJECT)}: {len(clean)} rows, "
      f"{clean['iso3'].nunique()} countries, years {clean['year'].min()}-{clean['year'].max()}")
print(f"  Missing values (left blank): {clean['mmr'].isna().sum()}")
