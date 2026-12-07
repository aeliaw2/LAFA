# Data Licenses

The code in this repository (the scripts in [`scripts/`](scripts/) and [`run_all.sh`](run_all.sh)) is released under the MIT License: see [`LICENSE`](LICENSE). The data files are not covered by the MIT License. They keep the terms of their original sources.

## Source data

| Files | Source | License or terms of use |
|---|---|---|
| [`data/raw/faostat_food_security.zip`](data/raw/faostat_food_security.zip) | Food and Agriculture Organization of the United Nations (FAO), FAOSTAT Suite of Food Security Indicators | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) |
| [`data/raw/wdi_gdp_per_capita.json`](data/raw/wdi_gdp_per_capita.json), [`data/raw/wdi_countries.json`](data/raw/wdi_countries.json) | World Bank, World Development Indicators | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), under the World Bank's [terms of use for datasets](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) |
| [`data/raw/sdg_maternal_mortality.json`](data/raw/sdg_maternal_mortality.json) | United Nations Statistics Division, Global SDG Indicators Database | UN Statistics Division terms of use: free to copy and redistribute, provided the source is cited ([UNdata terms of use](https://data.un.org/Host.aspx?Content=UNdataUse)) |

## Derived data

The files in [`data/cleaned/`](data/cleaned/), [`data/integrated/`](data/integrated/), [`reports/`](reports/) and [`figures/`](figures/) are modified versions of the source data. The changes we made are described in the "Data cleaning" section of [`README.md`](README.md). We release our own contributions to these files under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The source terms above still apply to the underlying data, so anyone reusing these files should credit both this project and the original sources:

- FAO. *FAOSTAT: Suite of Food Security Indicators.* https://www.fao.org/faostat/en/#data/FS
- United Nations Statistics Division. *SDG indicator 3.1.1: Maternal mortality ratio (SH_STA_MORT).* Global SDG Indicators Database. https://unstats.un.org/sdgs/dataportal
- World Bank. *World Development Indicators: GDP per capita (current US$), NY.GDP.PCAP.CD.* https://databank.worldbank.org/source/world-development-indicators
