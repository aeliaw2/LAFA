#!/usr/bin/env python3
"""Analyze the IS 477 integrated country-period dataset.

Run from the repository root:
    python scripts/analyze.py --input data/integrated/integrated.csv

Outputs:
    figures/gdp_vs_undernourishment.png
    figures/gdp_vs_maternal_mortality.png
    figures/undernourishment_vs_maternal_mortality.png
    reports/analysis_results.txt

Requires pandas, numpy, matplotlib and scipy (pandas uses scipy for Spearman correlations). This script does not download or modify source data.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ALIASES = {
    "gdp": ["gdp_per_capita", "gdp_per_capita_usd", "gdp_pc", "gdp", "gdp_per_capita_current_usd", "ny_gdp_pcap_cd"],
    "food": ["undernourishment", "undernourishment_pct", "prevalence_undernourishment", "prevalence_of_undernourishment", "pou", "food_insecurity", "faostat_value"],
    "mmr": ["maternal_mortality", "maternal_mortality_ratio", "mmr", "sdg_maternal_mortality", "maternal_mortality_rate"],
    "country": ["iso3", "country_code", "country_iso3", "iso3_code", "country"],
    "year": ["year", "middle_year", "mid_year", "window_mid_year"],
}


def normalize(name):
    return "_".join(str(name).strip().lower().replace("%", "pct").replace("$", "usd").replace("-", "_").split())


def find_column(columns, concept):
    normalized = {normalize(c): c for c in columns}
    for name in ALIASES[concept]:
        if name in normalized:
            return normalized[name]
    return None


def plot_pair(df, first, second, filename, xlabel, ylabel, logx=False):
    pair = df[[first, second]].dropna()
    if logx:
        pair = pair[pair[first] > 0]
    if pair.empty:
        print(f"Skipped {filename.name}: no paired nonmissing values")
        return 0
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.scatter(pair[first], pair[second], alpha=0.38, s=24, edgecolors="none")
    if logx:
        ax.set_xscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(f"{ylabel} vs. {xlabel}")
    ax.grid(alpha=0.2)
    ax.text(0.98, 0.02, f"Paired observations: {len(pair):,}", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(filename, dpi=180)
    plt.close(fig)
    return len(pair)


def main():
    parser = argparse.ArgumentParser(description="Analyze integrated WDI/FAOSTAT/UN SDG data")
    parser.add_argument("--input", type=Path, help="Path to the integrated CSV")
    parser.add_argument("--figures", type=Path, default=Path("figures"))
    parser.add_argument("--report", type=Path, default=Path("reports/analysis_results.txt"))
    args = parser.parse_args()

    if args.input:
        source = args.input
    else:
        candidates = sorted(Path("data/integrated").glob("*.csv"))
        if len(candidates) != 1:
            parser.error("Supply --input data/integrated/YOUR_FILE.csv (exactly one CSV was not found in data/integrated/)")
        source = candidates[0]
    if not source.is_file():
        parser.error(f"Cannot find integrated data: {source}")

    df = pd.read_csv(source, low_memory=False)
    cols = {key: find_column(df.columns, key) for key in ALIASES}
    missing = [k for k in ("gdp", "food", "mmr") if cols[k] is None]
    if missing:
        parser.error("Missing columns for " + ", ".join(missing) + ". Available columns: " + ", ".join(df.columns))

    values = pd.DataFrame(index=df.index)
    for key in ("gdp", "food", "mmr"):
        values[key] = pd.to_numeric(df[cols[key]], errors="coerce")
    # Values should not be changed or filled during analysis; invalid cases are excluded only from affected plots.
    values.loc[values["gdp"] <= 0, "gdp"] = np.nan
    values.loc[(values["food"] < 0) | (values["food"] > 100), "food"] = np.nan
    values.loc[values["mmr"] < 0, "mmr"] = np.nan

    args.figures.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    charts = [
        ("gdp", "food", "gdp_vs_undernourishment.png", "GDP per capita (current US$, log scale)", "Prevalence of undernourishment (%)", True),
        ("gdp", "mmr", "gdp_vs_maternal_mortality.png", "GDP per capita (current US$, log scale)", "Maternal mortality ratio (per 100,000 live births)", True),
        ("food", "mmr", "undernourishment_vs_maternal_mortality.png", "Prevalence of undernourishment (%)", "Maternal mortality ratio (per 100,000 live births)", False),
    ]
    lines = [f"IS 477 analysis: {source}", f"Rows in integrated table: {len(df):,}"]
    if cols["country"]:
        lines.append(f"Distinct country identifiers: {df[cols['country']].nunique(dropna=True):,}")
    if cols["year"]:
        year = pd.to_numeric(df[cols["year"]], errors="coerce").dropna()
        if not year.empty:
            lines.append(f"Year range (middle years if 3-year windows): {int(year.min())}–{int(year.max())}")
    for key, label in (("gdp", "GDP per capita"), ("food", "Undernourishment"), ("mmr", "Maternal mortality ratio")):
        lines.append(f"{label}: {values[key].notna().sum():,} available; {values[key].isna().sum():,} missing/invalid")
    lines.append("\nPairwise correlations use available country-period rows and are descriptive, not causal.")
    for x, y, fname, xlabel, ylabel, logx in charts:
        n = plot_pair(values, x, y, args.figures / fname, xlabel, ylabel, logx)
        pair = values[[x, y]].dropna()
        if n >= 3 and pair[x].nunique() > 1 and pair[y].nunique() > 1:
            pearson = pair[x].corr(pair[y], method="pearson")
            spearman = pair[x].corr(pair[y], method="spearman")
            lines.append(f"{fname}: N={n:,}, Pearson r={pearson:.3f}, Spearman rho={spearman:.3f}")
        else:
            lines.append(f"{fname}: N={n:,}, correlation unavailable (insufficient variation/data)")
    complete = values.dropna()
    lines.append(f"Rows with all three indicators: {len(complete):,}")

    # Supporting question 3: change over time. Compare the first window with the last window
    # that has three full years of maternal mortality (the SDG data end in 2023).
    if {"window", "iso3"} <= set(df.columns):
        first, last = "2000-2002", "2021-2023"
        lines.append(f"\nChange over time, {first} vs {last} (countries with a value in both windows):")
        for key, label in (("gdp", "GDP per capita"), ("food", "Undernourishment"), ("mmr", "Maternal mortality ratio")):
            start = values.loc[df["window"] == first, key].set_axis(df.loc[df["window"] == first, "iso3"])
            end = values.loc[df["window"] == last, key].set_axis(df.loc[df["window"] == last, "iso3"])
            both = pd.concat([start, end], axis=1, keys=["start", "end"]).dropna()
            lines.append(f"{label}: N={len(both)}, median {both['start'].median():,.1f} -> {both['end'].median():,.1f}; "
                         f"fell in {(both['end'] < both['start']).sum()}, unchanged in {(both['end'] == both['start']).sum()}, "
                         f"rose in {(both['end'] > both['start']).sum()}")
    lines.append("\nNote: Some country-period observations may repeat countries across years. Interpret correlations as pooled descriptive associations, not independent country-level tests.")
    args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nCreated charts in {args.figures}/ and analysis report at {args.report}")


if __name__ == "__main__":
    main()
