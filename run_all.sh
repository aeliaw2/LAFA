#!/usr/bin/env bash
# Runs the whole workflow from the project root:  bash run_all.sh
# Stops at the first error. Needs internet access for the SDG and WDI downloads.
set -euo pipefail
cd "$(dirname "$0")"

pip install -r requirements.txt

# 1. FAOSTAT: prevalence of undernourishment
python scripts/acquire_faostat.py
python scripts/assess_faostat.py
python scripts/clean_faostat.py

# 2. UN SDG: maternal mortality ratio
python scripts/acquire_sdg.py
python scripts/assess_sdg.py
python scripts/clean_sdg.py

# 3. World Bank WDI: GDP per capita
python scripts/acquire_wdi.py
python scripts/assess_wdi.py
python scripts/clean_wdi.py

# 4. Integrate, re-check quality, analyze
python scripts/integrate.py
python scripts/assess_integrated.py
python scripts/analyze.py --input data/integrated/integrated.csv
