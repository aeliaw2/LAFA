"""Workflow step: quality assessment of the raw UN SDG maternal mortality data (before cleaning).

Run from the project folder:  python scripts/assess_sdg.py

Reads data/raw/sdg_maternal_mortality.json (the API response saved by acquire_sdg.py)
and checks accuracy, completeness, timeliness and consistency. Prints the results and
saves them to reports/sdg_quality.txt. It does not change any data.
"""
import json
from pathlib import Path

import pandas as pd
import pycountry

from country_codes import m49_to_iso3  # shared helper: pads "4" to "004", then M49 -> ISO3

PROJECT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT / "data" / "raw" / "sdg_maternal_mortality.json"
REPORT_FILE = PROJECT / "reports" / "sdg_quality.txt"

lines = []


def report(text=""):
    """Print a line and also keep it for the report file."""
    print(text)
    lines.append(text)


# Load the records as the API returned them. json_normalize flattens nested fields,
# e.g. {"attributes": {"Units": ...}} becomes the column "attributes.Units".
body = json.loads(RAW_FILE.read_text(encoding="utf-8"))
df = pd.json_normalize(body["data"])
needed = ["geoAreaCode", "geoAreaName", "timePeriodStart", "value"]
if any(column not in df.columns for column in needed):
    raise SystemExit(f"ERROR: expected columns {needed}, found {list(df.columns)}")
for column in ["lowerBound", "upperBound", "series", "attributes.Units",
               "attributes.Nature", "dimensions.Reporting Type"]:
    if column not in df.columns:
        df[column] = pd.NA  # optional fields: report them as empty if the API left them out

# Helper columns used by the checks below
df["code"] = df["geoAreaCode"].astype(str)
df["iso3"] = df["code"].map(m49_to_iso3)  # regions and aggregates have no ISO3 code
df["year"] = pd.to_numeric(df["timePeriodStart"], errors="coerce")
df["value_num"] = pd.to_numeric(df["value"], errors="coerce")  # text and blanks -> NaN
df["lower_num"] = pd.to_numeric(df["lowerBound"], errors="coerce")
df["upper_num"] = pd.to_numeric(df["upperBound"], errors="coerce")
countries = df[df["iso3"].notna()]

n_areas = df["code"].nunique()
n_countries = countries["iso3"].nunique()
report("UN SDG quality assessment: Maternal mortality ratio (SH_STA_MORT, per 100,000 live births)")
report(f"Rows: {len(df)} | Areas: {n_areas} ({n_countries} countries, "
       f"{n_areas - n_countries} regions or aggregates)")
regions = sorted(df.loc[df["iso3"].isna(), "geoAreaName"].unique())
report(f"Areas without an ISO3 code (regions/aggregates): {'; '.join(regions)}")

# ---------------- ACCURACY ----------------
report("\n== ACCURACY ==")
not_number = df["value"].notna() & df["value_num"].isna()
report(f"Values that are not numbers: {not_number.sum()} "
       f"{df.loc[not_number, 'value'].value_counts().to_dict()}")
report(f"Negative values: {(df['value_num'] < 0).sum()}")
report(f"Country values range from {countries['value_num'].min()} to {countries['value_num'].max()}")
highest = countries.nlargest(3, "value_num")[["geoAreaName", "year", "value_num"]]
report("Highest country values (check they are plausible): " + "; ".join(
    f"{row.geoAreaName} {row.year:.0f}: {row.value_num:g}" for row in highest.itertuples()))
report(f"Nature of the values: {df['attributes.Nature'].value_counts(dropna=False).to_dict()} "
       "(M = modelled estimate)")

# ---------------- COMPLETENESS ----------------
report("\n== COMPLETENESS ==")
report("Column completeness (% of rows filled in):")
for column in ["geoAreaCode", "geoAreaName", "timePeriodStart", "value", "lowerBound", "upperBound"]:
    report(f"  {column}: {df[column].notna().mean() * 100:.1f}%")
missing = df["value_num"].isna()
report(f"Rows with no numeric value: {missing.sum()} of {len(df)} ({missing.mean() * 100:.1f}%)")
# The API only returns rows that exist, so missing country-years are absent rather than blank
years = sorted(countries["year"].dropna().unique())
expected = n_countries * len(years)
present = countries.drop_duplicates(["iso3", "year"]).shape[0]
report(f"Country-years present: {present} of {expected} possible "
       f"({n_countries} countries x {len(years)} years); {expected - present} absent")
per_country = countries.groupby("geoAreaName")["year"].nunique()
short = per_country[per_country < len(years)].sort_values()
report(f"Countries missing at least one year: {len(short)}"
       + (": " + "; ".join(f"{name} ({n} years)" for name, n in short.items()) if len(short) else ""))
report(f"Countries covered: {n_countries} of {len(pycountry.countries)} "
       "countries and territories in ISO 3166")
per_year = countries.dropna(subset=["value_num"]).groupby("year")["iso3"].nunique()
report(f"Countries with a value in each year: {per_year.min()} to {per_year.max()}")

# ---------------- TIMELINESS ----------------
report("\n== TIMELINESS ==")
first, last = int(min(years)), int(max(years))
report(f"Years: {len(years)}, from {first} to {last}")
report(f"Countries with a value in the latest year ({last}): {per_year.get(last, 0)}")
report(f"FAOSTAT's 3-year windows run to 2023-2025, so windows ending after {last} "
       "will average fewer than 3 years of maternal mortality")

# ---------------- CONSISTENCY ----------------
report("\n== CONSISTENCY ==")
report(f"Series codes: {df['series'].dropna().unique().tolist()}")
report(f"Units used: {df['attributes.Units'].dropna().unique().tolist()}")
report(f"Reporting types: {df['dimensions.Reporting Type'].value_counts(dropna=False).to_dict()} "
       "(G = global estimates)")
not_whole = df["year"].notna() & (df["year"] % 1 != 0)
report(f"Years that are not whole numbers: {not_whole.sum()}")
report(f"Duplicate area-year rows: {df.duplicated(['code', 'year']).sum()}")
names_per_code = df.groupby("code")["geoAreaName"].nunique()
report(f"Codes used with more than one name: {(names_per_code > 1).sum()}")
short_codes = df["code"].str.len() < 3
report(f"M49 codes stored without leading zeros (e.g. '4' instead of '004'): "
       f"{df.loc[short_codes, 'code'].nunique()} of {n_areas} codes")
has_bounds = df[["value_num", "lower_num", "upper_num"]].notna().all(axis=1)
outside = has_bounds & ~df["value_num"].between(df["lower_num"], df["upper_num"])
report(f"Values outside their own lower-upper bounds: {outside.sum()} of {has_bounds.sum()} rows with bounds")

# Save the report
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.write_text("\n".join(lines) + "\n")
print(f"\nSaved {REPORT_FILE.relative_to(PROJECT)}")
