# Data Dictionary

One table per data file. Blank cells in the CSV files mean the value is missing in the source; we never fill them in.

## `data/cleaned/faostat_undernourishment.csv`

One row per country and 3-year window (4,872 rows). Produced by [`scripts/clean_faostat.py`](../scripts/clean_faostat.py).

| Column | Type | Description | Example |
|---|---|---|---|
| `iso3` | text | ISO 3166-1 alpha-3 country code, converted from FAOSTAT's M49 code | `AFG` |
| `country` | text | Country name as published by FAOSTAT | `Afghanistan` |
| `window` | text | 3-year period the value averages | `2009-2011` |
| `year` | integer | Middle year of the window, used to join with the annual datasets | `2010` |
| `undernourishment_pct` | decimal (%) | Prevalence of undernourishment: share of the population without enough dietary energy, 3-year average. Blank if missing in FAOSTAT | `45.8` |
| `below_2_5` | true/false | True if FAOSTAT reported "<2.5"; the value is then stored as 2.5, an upper limit | `False` |

## `data/cleaned/sdg_maternal_mortality.csv`

One row per country and year (4,680 rows: 195 countries × 24 years, 2000–2023). A country-year missing from the source would have no row; in the current download none are missing. Produced by [`scripts/clean_sdg.py`](../scripts/clean_sdg.py).

| Column | Type | Description | Example |
|---|---|---|---|
| `iso3` | text | ISO 3166-1 alpha-3 country code, converted from the SDG database's M49 code | `SSD` |
| `country` | text | Country name as published in the SDG database | `South Sudan` |
| `year` | integer | Calendar year of the estimate | `2017` |
| `mmr` | decimal | Maternal mortality ratio: maternal deaths per 100,000 live births (modelled estimate). Blank if the source value was not a number | `1661.52114` |
| `mmr_lower` | decimal | Lower bound of the estimate's uncertainty range, same unit as `mmr` | — |
| `mmr_upper` | decimal | Upper bound of the estimate's uncertainty range, same unit as `mmr` | — |

## `data/cleaned/wdi_gdp_per_capita.csv`

One row per country and year (5,642 rows: 217 countries × 26 years, 2000–2025). Produced by [`scripts/clean_wdi.py`](../scripts/clean_wdi.py).

| Column | Type | Description | Example |
|---|---|---|---|
| `iso3` | text | ISO 3166-1 alpha-3 country code, from the World Bank's `countryiso3code` field | `AFG` |
| `country` | text | Country name as published by the World Bank | `Afghanistan` |
| `year` | integer | Calendar year | `2010` |
| `gdp_per_capita` | decimal (current US$) | GDP per capita in current US dollars (indicator NY.GDP.PCAP.CD), not adjusted for inflation. Blank if the World Bank has no value (214 rows) | `560.621505463146` |

## `data/integrated/integrated.csv`

One row per country and FAOSTAT 3-year window (4,872 rows), built by left-joining the other two datasets onto the FAOSTAT table on `iso3` and `year`. Produced by [`scripts/integrate.py`](../scripts/integrate.py). Blank cells mean no annual value was available in any of the window's three years.

| Column | Type | Description | Example |
|---|---|---|---|
| `iso3` | text | ISO 3166-1 alpha-3 country code. Join key, together with `year` | `AFG` |
| `country` | text | Country name as published by FAOSTAT | `Afghanistan` |
| `window` | text | FAOSTAT 3-year period | `2000-2002` |
| `year` | integer | Middle year of the window. Join key, together with `iso3` | `2001` |
| `undernourishment_pct` | decimal (%) | Prevalence of undernourishment, 3-year average from FAOSTAT. Blank if missing | `45.8` |
| `below_2_5` | true/false | True if FAOSTAT reported "<2.5"; the value is then stored as 2.5 | `False` |
| `gdp_per_capita` | decimal (current US$) | Mean of the annual World Bank GDP per capita values over the window's three years. Blank if no year had a value | `164.20` |
| `gdp_per_capita_n_years` | integer (0–3) | How many of the three years had a GDP value. 0 means `gdp_per_capita` is blank | `3` |
| `mmr` | decimal | Mean of the annual maternal mortality ratio (deaths per 100,000 live births) over the window's three years. Blank if no year had a value | `1315.03917` |
| `mmr_n_years` | integer (0–3) | How many of the three years had an `mmr` value. 0 means `mmr` is blank. The 2022–2024 window can have at most 2 and the 2023–2025 window at most 1, because the SDG data ends in 2023 | `3` |

The SDG uncertainty bounds (`mmr_lower`, `mmr_upper`) are not carried into this table.