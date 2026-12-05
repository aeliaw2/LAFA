import os
import pandas as pd
from country_codes import is_iso3_country

INPUT = "data/integrated/integrated.csv"
OUTPUT = "reports/integrated_quality.txt"

lines = []


def say(text=""):
    print(text)
    lines.append(str(text))


df = pd.read_csv(INPUT)
values = [c for c in ["undernourishment_pct", "gdp_per_capita", "mmr"] if c in df.columns]
counts = [c for c in df.columns if c.endswith("_n_years")]

say(f"POST-INTEGRATION QUALITY: {len(df)} rows, {df['iso3'].nunique()} countries")

say("\n== ACCURACY ==")
for c in values:
    say(f"{c}: min {df[c].min():.2f}, max {df[c].max():.2f}, negatives: {(df[c] < 0).sum()}")
for c in counts:
    say(f"{c} outside 0-3: {((df[c] < 0) | (df[c] > 3)).sum()}")

say("\n== COMPLETENESS ==")
say("Percent missing per column:")
say((df.isna().mean() * 100).round(1).to_string())
all_present = df[values].notna().all(axis=1)
say(f"Rows with every indicator: {all_present.sum()} of {len(df)} ({all_present.mean() * 100:.1f}%)")
say(f"Countries with at least one complete row: {df.loc[all_present, 'iso3'].nunique()}")

say("\n== TIMELINESS ==")
say(f"Windows: {df['window'].min()} to {df['window'].max()}")
for c in values:
    say(f"Latest middle year with a {c} value: {df.loc[df[c].notna(), 'year'].max()}")

say("\n== CONSISTENCY ==")
say(f"Duplicate iso3-year rows: {df.duplicated(['iso3', 'year']).sum()}")
say(f"Codes pycountry does not recognize: {sorted(c for c in df['iso3'].unique() if not is_iso3_country(c))}")
say(f"Codes with more than one country name: {(df.groupby('iso3')['country'].nunique() > 1).sum()}")
for c in values[1:]:
    mismatch = (df[c].isna() != (df[c + "_n_years"] == 0)).sum()
    say(f"{c}: rows where blank value and n_years=0 disagree: {mismatch}")

os.makedirs("reports", exist_ok=True)
with open(OUTPUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")