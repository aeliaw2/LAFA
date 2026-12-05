import os
import pandas as pd

FAOSTAT = "data/cleaned/faostat_undernourishment.csv"
WDI = "data/cleaned/wdi_gdp_per_capita.csv"
SDG = "data/cleaned/sdg_maternal_mortality.csv"  
OUTPUT = "data/integrated/integrated.csv"
LOG = "reports/integration_log.txt"

log_lines = []


def say(text=""):
    print(text)
    log_lines.append(str(text))


def add_three_year_average(table, path, column):
    if not os.path.exists(path):
        say(f"SKIPPED {column}: {path} not found")
        return table

    annual = pd.read_csv(path)
    say(f"\n{column}: {len(annual)} rows, {annual['iso3'].nunique()} countries, "
        f"{annual.duplicated(['iso3', 'year']).sum()} duplicate country-year rows")

    # Countries that are in one file but not the other
    fao_only = sorted(set(table["iso3"]) - set(annual["iso3"]))
    other_only = sorted(set(annual["iso3"]) - set(table["iso3"]))
    say(f"{column}: in FAOSTAT only ({len(fao_only)}): {fao_only}")
    say(f"{column}: in this dataset only ({len(other_only)}): {other_only}")

    copies = []
    for shift in (-1, 0, 1):
        copy = annual[["iso3", "year", column]].copy()
        copy["year"] = copy["year"] + shift
        copies.append(copy)
    stacked = pd.concat(copies)

    averages = stacked.groupby(["iso3", "year"])[column].agg(["mean", "count"]).reset_index()
    averages.columns = ["iso3", "year", column, column + "_n_years"]

    # Left join: keep every FAOSTAT row
    table = table.merge(averages, on=["iso3", "year"], how="left")
    table[column + "_n_years"] = table[column + "_n_years"].fillna(0).astype(int)

    say(f"{column}: rows by number of years averaged:")
    say(table[column + "_n_years"].value_counts().sort_index().to_string())
    return table


table = pd.read_csv(FAOSTAT)
say(f"FAOSTAT: {len(table)} rows, {table['iso3'].nunique()} countries")

table = add_three_year_average(table, WDI, "gdp_per_capita")
table = add_three_year_average(table, SDG, "mmr")

os.makedirs("data/integrated", exist_ok=True)
table.to_csv(OUTPUT, index=False)
say(f"\nWrote {OUTPUT}: {len(table)} rows")
say("Percent missing per column:")
say((table.isna().mean() * 100).round(1).to_string())

os.makedirs("reports", exist_ok=True)
with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(log_lines) + "\n")