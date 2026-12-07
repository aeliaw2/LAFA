# Economic Development, Food Insecurity, and Maternal Mortality Across Countries

## Contributors

- **Abigail Liaw**: FAOSTAT and UN SDG data pipelines (acquisition, quality assessment, cleaning), project coordination, the license and metadata files, and final README editing.
- **Hamza Ahmed**: Developed the Python data analysis script, generated visualizations examining relationships between GDP per capita, undernourishment, and maternal mortality, and wrote the Summary, Findings, and Challenges sections of this file.
- **Olusegun Fajinmi**: Worked on the World Bank WDI data pipeline (acquisition, quality assessment, cleaning), the run-all script and requirements file, the ethical and legal, workflow and reproducibility, and timeline sections of the project plan, and the Storage and organization, Reproducing and References sections of this README.
- **Shannon Ahn**: Shared country-code helper; integration of the datasets with 3-year averages and n_years tracking; post-integration quality assessment; integration diagram and integrated-table data dictionary entries.

## Summary

Our project examines how economic development and food insecurity are associated with maternal mortality across countries. We wanted to understand whether countries with higher GDP per capita tend to have lower maternal mortality rates, whether countries experiencing more undernourishment tend to have higher maternal mortality, and how these indicators have changed over time. These questions are important because economic conditions and access to food can be closely related to very serious health outcomes. Our goal was to identify patterns in the available data rather than prove that one factor directly causes another.

Throughout our project, we used three datasets from reliable international organizations. The World Bank's World Development Indicators provided GDP per capita in current US dollars. FAOSTAT's Suite of Food Security Indicators provided the prevalence of undernourishment, which measures the percentage of the population without sufficient dietary energy. The United Nations Global SDG Database provided maternal mortality ratios, measured as maternal deaths per 100,000 live births. Together, these datasets allowed us to compare economic development, food insecurity, and maternal health across countries.

A major focus of our project was preparing and combining these datasets. Since each source uses different formats, country identifiers, and reporting periods, we needed to clean and standardize the information before analyzing it. We converted country identifiers into ISO3 codes, removed regional groups that could cause inconsistencies, and kept missing values blank rather than filling them with assumptions. FAOSTAT also reports undernourishment in three-year averages, so we calculated corresponding averages for the annual GDP and maternal mortality data. We tracked how many years contributed to each average to identify incomplete observations.

Our work follows the Data Science Pipeline lifecycle from class: we formulated research questions, collected the data with checksum-verified scripts, stored it in raw, cleaned and integrated folders, assessed, cleaned and integrated it, and finished with descriptive analysis. The steps were not strictly linear: when the UN data's original country codes could not be matched, we went back and collected it again.

After integration, our final dataset contained 4,872 records representing 203 countries across 24 three-year reporting periods. Of these records, 3,915 contained values for all three indicators. We assessed data quality by checking accuracy, completeness, timeliness, and consistency. The assessment found no duplicate country-year records, negative indicator values, or unrecognized ISO3 country codes.

Our analysis used Python to generate scatterplots and calculate Pearson and Spearman correlations between the indicators. GDP per capita had a negative relationship with undernourishment (Pearson correlation of -0.416) and maternal mortality (-0.378). Undernourishment had a positive relationship with maternal mortality (0.643). Spearman rank correlations were stronger for all three pairs (-0.813, -0.808 and 0.821), showing the relationships are strong but not straight lines. These results suggest that countries with higher incomes generally experience lower levels of food insecurity and maternal mortality, while countries with greater food insecurity often experience higher maternal mortality.

However, our results have several limitations. Some countries had missing observations, and the latest reporting periods did not contain complete maternal mortality data. Additionally, the same countries appeared across multiple overlapping periods, meaning observations were not fully independent. Our analysis identifies associations but does not establish causal relationships.

Overall, our project demonstrates how data from multiple sources can be cleaned, standardized, and integrated to investigate important global issues. By documenting each step and creating a reproducible Python workflow, we aimed to make our analysis transparent and reliable. Our findings highlight meaningful relationships between economic development, food security, and maternal health while focusing on proper data curation.

## Data profile

### FAOSTAT: Prevalence of undernourishment

- **Source:** Food and Agriculture Organization of the United Nations (FAO), FAOSTAT Suite of Food Security Indicators (bulk download for the Food Security domain)
- **Raw file:** [`data/raw/faostat_food_security.zip`](data/raw/faostat_food_security.zip) (2.2 MB) with its SHA-256 checksum [`faostat_food_security.zip.sha256`](data/raw/faostat_food_security.zip.sha256), downloaded by [`scripts/acquire_faostat.py`](scripts/acquire_faostat.py)
- **Cleaned file:** [`data/cleaned/faostat_undernourishment.csv`](data/cleaned/faostat_undernourishment.csv)

The zip holds the whole Food Security domain as one "normalized" (long-format) CSV, `Food_Security_Data_E_All_Data_(Normalized).csv` (52 MB), plus lookup tables for area codes, items, elements and flags. Each row is one value for one area, indicator ("item"), element and period, with the columns Area Code, Area Code (M49), Area, Item Code, Item, Element Code, Element, Year Code, Year, Unit, Value, Flag and Note. We keep the zip compressed in the repository and our scripts read the CSV directly from it.

We use one indicator: the prevalence of undernourishment (item code 210041), the percentage of the population whose usual food consumption does not provide enough dietary energy. FAO publishes it only as 3-year averages, so the Year column holds windows such as "2009-2011". The indicator has 5,904 rows covering 246 areas (203 countries and 43 regions or aggregates) and 24 windows, from 2000–2002 to 2023–2025. All values are FAO estimates (flag E), missing values have flag O, values below 2.5% are published as the text "<2.5" instead of a number, and M49 country codes are stored with a leading apostrophe ("'004").

After cleaning, the file has one row per country and window (203 countries × 24 windows = 4,872 rows). This country-window grid is the base table the other two datasets are joined to.

**Relation to the research questions:** undernourishment is our measure of food insecurity (supporting questions 2 and 3).

**Ethical and legal constraints:** FAOSTAT data are licensed under Creative Commons Attribution 4.0 (CC BY 4.0), which allows us to redistribute the raw file in this repository and to publish modified versions, as long as we credit FAO and state what we changed (see [Data cleaning](#data-cleaning) and [References](#references)). The data are national and regional aggregates, so they contain no personal information.

### World Bank WDI: GDP per capita

- **Source:** World Bank, World Development Indicators, indicator NY.GDP.PCAP.CD (GDP per capita, current US$), downloaded from the World Bank API
- **Raw files:** [`data/raw/wdi_gdp_per_capita.json`](data/raw/wdi_gdp_per_capita.json) and [`data/raw/wdi_countries.json`](data/raw/wdi_countries.json), with their SHA-256 checksums [`wdi_gdp_per_capita.json.sha256`](data/raw/wdi_gdp_per_capita.json.sha256) and [`wdi_countries.json.sha256`](data/raw/wdi_countries.json.sha256), downloaded by [`scripts/acquire_wdi.py`](scripts/acquire_wdi.py)
- **Cleaned file:** [`data/cleaned/wdi_gdp_per_capita.csv`](data/cleaned/wdi_gdp_per_capita.csv)

The full WDI download is about 198 MB, so we request only this one indicator, for 2000 to 2025. The API returns records in pages; [`acquire_wdi.py`](scripts/acquire_wdi.py) requests every page and saves all records in one JSON file. The file is semi-structured: a list of records, each with nested fields. The fields we use are the country name, `countryiso3code` (the ISO3 country code), `date` (the year, stored as text) and `value` (GDP per capita, blank when the World Bank has no value). The second file, `wdi_countries.json`, is the World Bank's country list. Each entry has a region, and regional and income groups carry the region "Aggregates", which is how we tell them apart from countries.

The download has 6,916 rows covering 26 years, 2000 to 2025. They hold 217 countries, 44 regional or income groups (such as World and High income), and 130 rows with no ISO3 code. Values range from $109.59 to $288,001.57. The highest values belong to Monaco and Liechtenstein, two very small, wealthy economies. After cleaning, the file has one row per country and year (217 countries × 26 years = 5,642 rows).

**Relation to the research questions:** GDP per capita is our measure of economic development (supporting questions 1 and 3).

**Ethical and legal constraints:** World Bank data are licensed under Creative Commons Attribution 4.0 (CC BY 4.0) unless an indicator's own metadata says otherwise. This allows us to redistribute the raw file in this repository and to publish modified versions, as long as we credit the World Bank and state what we changed (see [Data cleaning](#data-cleaning) and [References](#references)). Values are in current US dollars, so they are not adjusted for inflation or for price differences between countries, and comparisons across years or countries should keep that in mind. The data are national aggregates, so they contain no personal information.

### UN SDG Database: Maternal mortality ratio

- **Source:** United Nations Statistics Division, Global SDG Indicators Database, indicator 3.1.1, series SH_STA_MORT. The estimates are produced by the UN Maternal Mortality Estimation Inter-Agency Group (WHO, UNICEF, UNFPA, the World Bank Group and UN DESA Population Division).
- **Raw file:** [`data/raw/sdg_maternal_mortality.json`](data/raw/sdg_maternal_mortality.json) with its SHA-256 checksum [`sdg_maternal_mortality.json.sha256`](data/raw/sdg_maternal_mortality.json.sha256), downloaded by [`scripts/acquire_sdg.py`](scripts/acquire_sdg.py)
- **Cleaned file:** [`data/cleaned/sdg_maternal_mortality.csv`](data/cleaned/sdg_maternal_mortality.csv)

The data come from the SDG API, which returns records in pages; [`acquire_sdg.py`](scripts/acquire_sdg.py) requests every page and saves all records in one JSON file. The file is semi-structured: a list of records, each with nested fields. The fields we use are `geoAreaCode` (M49 code, stored without leading zeros, e.g. "4" for Afghanistan), `geoAreaName`, `timePeriodStart` (the year, stored as a decimal such as 2015.0), `value` (the maternal mortality ratio, stored as text), `lowerBound` and `upperBound` (the uncertainty range of each estimate), `attributes.Units`, `attributes.Nature` (M = modelled estimate) and `dimensions.Reporting Type`.

The maternal mortality ratio is the number of maternal deaths per 100,000 live births. The download has 5,640 records covering 235 areas (195 countries and 40 regions or aggregates, such as World, Sub-Saharan Africa and Small island developing States) and 24 years, from 2000 to 2023. Every country value is a modelled estimate (Nature "M"); the 960 records with Nature "N" are exactly the 40 regions and aggregates (40 × 24 years). After cleaning, the file has one row per country and year (195 countries × 24 years = 4,680 rows).

**Relation to the research questions:** maternal mortality is the outcome in all three research questions.

**Ethical and legal constraints:** the data are published under the UN Statistics Division's terms of use for UNdata and SDG data, which allow reuse with attribution. We cite the source and state our changes. The values are modelled estimates with wide uncertainty ranges in countries with weak death registration, so we keep the bounds and avoid over-interpreting small differences between countries. The data are national and regional aggregates, so they contain no personal information.

### Storage and organization

Everything lives in one GitHub repository with one folder per kind of file:

| Folder | What it holds |
|---|---|
| [`data/raw/`](data/raw/) | Original downloads, exactly as received, each with a `.sha256` checksum file |
| [`data/cleaned/`](data/cleaned/) | One cleaned CSV per dataset |
| [`data/integrated/`](data/integrated/) | The combined country-period table, `integrated.csv` |
| [`scripts/`](scripts/) | One script per step, plus the shared helper `country_codes.py` |
| [`reports/`](reports/) | Quality-check results, the integration log and the analysis results (plain text) |
| [`figures/`](figures/) | The three scatterplots (PNG) |
| [`docs/`](docs/) | The data dictionary |

[`run_all.sh`](run_all.sh), [`requirements.txt`](requirements.txt), [`pip_freeze.txt`](pip_freeze.txt), [`metadata.json`](metadata.json), [`LICENSE`](LICENSE), [`DATA_LICENSE.md`](DATA_LICENSE.md), `README.md`, [`ProjectPlan.md`](ProjectPlan.md) and [`StatusReport.md`](StatusReport.md) sit in the project root.

**Naming conventions:** file names are lowercase with underscores. Data files start with their source (`faostat_`, `sdg_`, `wdi_`), and scripts start with the step they do (`acquire_`, `assess_`, `clean_`). A checksum file has the raw file's name plus `.sha256`. All datasets share the column names `iso3` and `year`, so they join without renaming.

**File formats:** raw files stay in the format we downloaded them in: a zip holding a CSV for FAOSTAT, and JSON for the UN SDG and WDI data. Everything we produce is CSV (cleaned and integrated data), plain text (reports) or PNG (figures). The largest file is the 4.4 MB SDG download, well under GitHub's 50 MB limit, so we don't need Box.

**Licenses and metadata:** our code is released under the MIT License ([`LICENSE`](LICENSE)), and the data files keep their sources' terms, listed in [`DATA_LICENSE.md`](DATA_LICENSE.md). [`metadata.json`](metadata.json) describes the project with the DCAT vocabulary, and [`docs/data_dictionary.md`](docs/data_dictionary.md) describes every column of the cleaned and integrated files.

## Data quality

### Before integration

#### FAOSTAT

Full results: [`reports/faostat_quality.txt`](reports/faostat_quality.txt), produced by [`scripts/assess_faostat.py`](scripts/assess_faostat.py).

- **Accuracy:** all numeric values are within the valid 0–100% range (2.5% to 72.5%), but 1,452 values are the text "<2.5". Every value is a modelled FAO estimate (flag E), not a direct measurement.
- **Completeness:** 882 of 5,904 values (14.9%) are missing, all flagged O. 34 of the 203 countries have no values at all, mostly small states and territories such as Andorra, Nauru and Singapore. In each window, 166–168 countries have a value.
- **Timeliness:** 24 windows from 2000–2002 to 2023–2025; the latest window ends in 2025.
- **Consistency:** one unit (%), every period in "YYYY-YYYY" format and exactly three years long, no duplicate country-window rows, and every missing value has flag O. All 5,904 M49 codes carry a leading apostrophe, so they don't match other sources until it is removed.

#### World Bank WDI

Full results: [`reports/wdi_quality.txt`](reports/wdi_quality.txt), produced by [`scripts/assess_wdi.py`](scripts/assess_wdi.py).

- **Accuracy:** all values are numbers, and none is zero or negative. Values range from $109.59 to $288,001.57 (Monaco in 2024), with a median of $5,569.17. All are in current US dollars, so they are not adjusted for inflation.
- **Completeness:** 214 of 5,642 country-years (3.8%) are missing. Three countries have no values at all (British Virgin Islands, Gibraltar and North Korea), and Eritrea has none after 2011. In each year, 186 to 214 countries have a value.
- **Timeliness:** 26 years, from 2000 to 2025. 186 countries have a value in the latest year, 2025.
- **Consistency:** one unit (current US$), every year is a four-digit number, and there are no duplicate country-year rows. The file already uses ISO3 codes, so no code conversion is needed. It also contains 130 rows with no ISO3 code and 44 regional or income groups, which cleaning removes.

#### UN SDG

Full results: [`reports/sdg_quality.txt`](reports/sdg_quality.txt), produced by [`scripts/assess_sdg.py`](scripts/assess_sdg.py).

- **Accuracy:** all 5,640 values are numeric and none is negative. Country values range from 0.1 to 1,661.5 deaths per 100,000 live births, and the highest values (South Sudan and the Central African Republic) are plausible for countries with very high maternal mortality. Every country value is a modelled estimate with lower and upper bounds, and no value falls outside its own bounds.
- **Completeness:** every field is filled in for every record, and all 195 countries have a value in all 24 years (4,680 of 4,680 country-years). The 195 countries are 195 of the 249 countries and territories in ISO 3166.
- **Timeliness:** 24 years from 2000 to 2023. Because FAOSTAT's windows run to 2023–2025, the 2022–2024 window can average only two years of maternal mortality and the 2023–2025 window only one.
- **Consistency:** one series, one unit (per 100,000 live births), one reporting type (global estimates), whole-number years, no duplicate area-years, and each code always has the same name. 46 of the 235 M49 codes are stored without leading zeros ("4" instead of "004"), so they don't match FAOSTAT's codes until they are padded.

#### Why integration is feasible

The three datasets describe the same entities (countries) over overlapping periods, so they can be joined on country and year.

- **Country key:** All three can be expressed as ISO3 codes. FAOSTAT's M49 codes and the UN SDG M49 codes convert with `pycountry` through the shared helper [`scripts/country_codes.py`](scripts/country_codes.py), and the World Bank file already uses ISO3.
- **Time key:** FAOSTAT reports 3-year averages, while WDI and the UN SDG data are annual. We label each FAOSTAT window with its middle year and average the annual data over the same three years.
- **Overlap:** The three sources share the windows from 2000–2002 to 2023–2025. The cleaned WDI file covers 2000–2025 and the cleaned SDG file covers 2000–2023, so the last two windows rest on fewer SDG years. 192 of FAOSTAT's 203 countries appear in all three datasets. The other 11 are small states and territories (for example Taiwan, Greenland and Bermuda). 

### After integration

[`scripts/assess_integrated.py`](scripts/assess_integrated.py) repeats the four quality checks on [`data/integrated/integrated.csv`](data/integrated/integrated.csv). Full results: [`reports/integrated_quality.txt`](reports/integrated_quality.txt). The join log is in [`reports/integration_log.txt`](reports/integration_log.txt).

- **Accuracy:** No values are negative. Undernourishment ranges from 2.5% to 72.5%, GDP per capita from $114.95 to $139,421.49, and maternal mortality from 0.11 to 1,586.29 deaths per 100,000 live births. The Cook Islands has by far the lowest maternal mortality (about 0.1 to 0.3, while the next lowest country, Poland, averages about 3.1). We confirmed the cleaned values match the source, so we kept them but treat the Cook Islands as a possible outlier. Every `n_years` value is between 0 and 3.
- **Completeness:** The table still has 4,872 rows, so the join added and removed none. Missing values: 17.6% for undernourishment, 3.2% for GDP and 4.9% for maternal mortality. 3,915 rows (80.4%) have all three indicators, covering 164 of 203 countries. Four countries have no WDI data (Cook Islands, Niue, Tokelau, Taiwan) and ten have no SDG data (American Samoa, Bermuda, Greenland, Hong Kong, Macao, New Caledonia, Niue, French Polynesia, Tokelau, Taiwan). Eighteen WDI areas and two SDG areas (Monaco, San Marino) are not in FAOSTAT, so the join leaves them out.
- **Timeliness:** The windows run from 2000–2002 to 2023–2025. The SDG data ends in 2023, so the 2022–2024 window averages two years of maternal mortality and the 2023–2025 window averages one. Most rows average all three years (96.3% for GDP, 87.2% for maternal mortality).
- **Consistency:** There are no duplicate country-year rows, every ISO3 code is valid, each code has one country name, and a value is blank exactly when its `n_years` is 0.
  

## Data cleaning

### FAOSTAT

[`scripts/clean_faostat.py`](scripts/clean_faostat.py) produces [`data/cleaned/faostat_undernourishment.csv`](data/cleaned/faostat_undernourishment.csv) (4,872 rows).

| Operation | Quality issue it addresses |
|---|---|
| Keep only item 210041 (prevalence of undernourishment), element "Value" | The file holds many indicators; we need one |
| Remove the apostrophe from M49 codes (`'004` → `004`) and convert them to ISO3 with `pycountry` | Consistency: codes as stored can't match the other sources |
| Drop the 43 regions and aggregates, including FAOSTAT's combined "China" (mainland, Hong Kong, Macao and Taiwan); keep "China, mainland" as CHN | Regions would be counted alongside their own countries, and the combined "China" would duplicate CHN |
| Label each window with its middle year (2009–2011 → 2010) and keep the window text | Consistency: 3-year windows vs annual data in the other sources |
| Store `<2.5` as 2.5 and set `below_2_5` to True (1,205 rows) | Accuracy: non-numeric values. Without this, the countries with the least hunger would become missing |
| Leave the 858 missing values blank | Completeness: we don't invent values; integration records what is missing |
| Check that there are no duplicate country-windows and all values are between 0 and 100 | Confirms the cleaning worked |

### World Bank WDI

[`scripts/clean_wdi.py`](scripts/clean_wdi.py) produces [`data/cleaned/wdi_gdp_per_capita.csv`](data/cleaned/wdi_gdp_per_capita.csv) (5,642 rows: 217 countries × 26 years, 214 blank values). The World Bank already uses ISO3 codes, so the main work was removing rows that are not countries.

| Operation | Quality issue it addresses |
|---|---|
| Drop the 44 regional and income groups (World, High income, ...) that the World Bank labels "Aggregates" (1,144 rows) | Regions would be counted alongside their own countries |
| Drop the 130 rows with no ISO3 code | Consistency: they can't be matched to the other sources |
| Convert years from text to whole numbers (`"2015"` → `2015`) | Consistency: same year type as the other sources |
| Convert values to numbers; the 214 missing country-years stay blank, not 0 | Accuracy and completeness: no invented values |

### UN SDG

[`scripts/clean_sdg.py`](scripts/clean_sdg.py) produces [`data/cleaned/sdg_maternal_mortality.csv`](data/cleaned/sdg_maternal_mortality.csv) (4,680 rows: 195 countries × 24 years, no blank values). The data needed less cleaning than FAOSTAT: the main work was making the country codes and years match the other sources.

| Operation | Quality issue it addresses |
|---|---|
| Keep only global estimates (Reporting Type G). All 5,640 records are G today, so this removes nothing, but it protects the workflow if a future download mixes in national data | Consistency: one comparable estimate per country and year |
| Pad M49 codes to three digits (`4` → `004`) and convert them to ISO3 with the shared helper [`scripts/country_codes.py`](scripts/country_codes.py) | Consistency: codes as stored can't match the other sources |
| Drop the 40 regions and aggregates (World, Sub-Saharan Africa, Least Developed Countries, ...) | Regions would be counted alongside their own countries |
| Convert years from decimals to whole numbers (2015.0 → 2015) | Consistency: same year type as the other sources |
| Convert values and bounds from text to numbers; anything non-numeric becomes blank, not 0 | Accuracy: text values; completeness: no invented values |
| Keep missing country-years absent rather than filling them | Completeness: integration records how many years each window averages |
| Check that there are no duplicate country-years and no negative values | Confirms the cleaning worked |

### Integration

We combined the three cleaned datasets into one table with [`scripts/integrate.py`](scripts/integrate.py). It reads the [FAOSTAT](data/cleaned/faostat_undernourishment.csv), [WDI](data/cleaned/wdi_gdp_per_capita.csv) and [UN SDG](data/cleaned/sdg_maternal_mortality.csv) files and writes [`data/integrated/integrated.csv`](data/integrated/integrated.csv). Everything it finds along the way is saved in [`reports/integration_log.txt`](reports/integration_log.txt).

```mermaid
flowchart LR
    F["faostat_undernourishment.csv<br/>iso3, window, year, undernourishment_pct"] --> J
    W["wdi_gdp_per_capita.csv<br/>iso3, year, gdp_per_capita"] --> A1["3-year average<br/>+ gdp_per_capita_n_years"] --> J
    S["sdg_maternal_mortality.csv<br/>iso3, year, mmr"] --> A2["3-year average<br/>+ mmr_n_years"] --> J
    J{{"Left join on iso3 + year<br/>FAOSTAT defines the grid"}} --> I["integrated.csv<br/>one row per country per window"]
```

**How we match the data.** Each row in the final table is one country in one FAOSTAT window, identified by its ISO3 code and the window's middle year (for example, 2009–2011 becomes 2010). This works because all three datasets use ISO3 codes after cleaning, and the middle year gives us a shared time key.

**How we handle the years.** FAOSTAT reports 3-year averages, but GDP and maternal mortality are reported one year at a time. For each window, we average the annual values from the same three years. We also add two columns, `gdp_per_capita_n_years` and `mmr_n_years`, that show how many of those three years actually had data (0 to 3). That way, an average built from only one or two years is easy to spot. This matters most for maternal mortality, which ends in 2023, so the last two windows rest on fewer years.

**Why a left join.** We join the averaged data onto FAOSTAT's 4,872 country-window rows, so FAOSTAT sets the grid. We chose this over an outer join because an outer join would add rows that don't belong to any FAOSTAT window: middle years such as 1999, 2000, 2025 and 2026, and the 20 WDI and SDG areas that aren't in FAOSTAT. The row count stayed at 4,872 after joining, which tells us nothing was lost or duplicated.

**Missing data and unmatched countries.** We never fill in or estimate missing values. They stay blank, and the `n_years` column records the gap. Countries that appear in only one dataset aren't silently dropped either. The log lists them: four FAOSTAT countries have no WDI data, ten have no SDG data, and 18 WDI areas and 2 SDG areas aren't in FAOSTAT. Before averaging, the script also counts duplicate country-year rows in each input and writes the count to the log (it was 0 for both).

**Country codes.** The shared helper [`scripts/country_codes.py`](scripts/country_codes.py) holds our country-code rules, including the special case for China: FAOSTAT's combined "China" is excluded and "China, mainland" maps to CHN. This keeps China from being matched to the wrong entity. The output columns are described in [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Findings

After cleaning and integrating our three datasets, we analyzed the relationships between GDP per capita, undernourishment, and maternal mortality across countries. Our final dataset contained 4,872 records from 203 countries, with 3,915 records containing complete information for all three indicators. We used [`scripts/analyze.py`](scripts/analyze.py) to generate three scatterplots and calculate Pearson and Spearman correlations; every number below is in [`reports/analysis_results.txt`](reports/analysis_results.txt). Pearson correlation measures the strength of a linear relationship, while Spearman correlation measures how consistently two variables move together in rank order.

**GDP per Capita and Undernourishment**

Our first analysis examined whether countries with higher GDP per capita tend to experience less undernourishment. Using 3,963 paired observations, we found a Pearson correlation of -0.416 and a Spearman correlation of -0.813. These results indicate a negative relationship between economic development and food insecurity.

Countries with higher GDP per capita generally had lower percentages of undernourished populations. However, the relationship was not perfectly linear, suggesting that economic development alone does not explain differences in food security. Other factors, such as food distribution, agricultural conditions, and government policies, may also influence undernourishment.

![Scatterplot of GDP per capita (log scale) against the prevalence of undernourishment](figures/gdp_vs_undernourishment.png)

**GDP per Capita and Maternal Mortality**

Our second analysis compared GDP per capita with maternal mortality ratios. Using 4,549 paired observations, we found a Pearson correlation of -0.378 and a Spearman correlation of -0.808.

These results suggest that higher-income countries generally experience lower maternal mortality rates. Countries with greater economic resources may have better access to health care, medical facilities, and maternal health services. However, our analysis did not directly measure these factors, so we cannot determine whether they explain the observed relationship. The differences between countries also show that income is not the only factor associated with maternal mortality.

![Scatterplot of GDP per capita (log scale) against the maternal mortality ratio](figures/gdp_vs_maternal_mortality.png)

**Undernourishment and Maternal Mortality**

Our third analysis examined the relationship between undernourishment and maternal mortality. Using 3,942 paired observations, we found a Pearson correlation of 0.643 and a Spearman correlation of 0.821.

This was the strongest positive relationship among our comparisons. Countries experiencing higher levels of undernourishment generally also experienced higher maternal mortality ratios. This suggests that food insecurity and maternal health outcomes are closely related to one another. However, other conditions, including economic inequality and access to health care, could influence both indicators.

![Scatterplot of the prevalence of undernourishment against the maternal mortality ratio](figures/undernourishment_vs_maternal_mortality.png)

**Change Over Time**

To answer our third question, we compared each country's first window (2000–2002) with the last window that has three full years of maternal mortality (2021–2023). Median maternal mortality fell from 70.6 to 63.2 deaths per 100,000 live births, and it fell in 149 of 193 countries. Median undernourishment fell from 9.3% to 5.2%; it fell in 93 of 166 countries and stayed the same in 39, almost all of which were already below 2.5% in both windows. Median GDP per capita rose from about $1,900 to $6,670 and rose in 190 of 194 countries, although these values are in current US dollars and are not adjusted for inflation.

**Overall Findings**

Overall, our findings support the general patterns we expected to observe. GDP per capita was negatively associated with both undernourishment and maternal mortality, while undernourishment was positively associated with maternal mortality. Over time, maternal mortality and undernourishment fell in most countries while GDP per capita rose.

We also identified important limitations in the data. Approximately 17.6% of undernourishment values, 3.2% of GDP values, and 4.9% of maternal mortality values were missing. Some reporting periods also contained incomplete annual observations. Additionally, countries appeared in multiple overlapping three-year windows, meaning the observations were not entirely independent of one another.

## Future work

**Lessons learned.** The hardest part of this project wasn't the analysis, it was getting three datasets from different sources to line up. Small details mattered a lot. FAOSTAT's combined "China" would have matched the wrong country, and its 3-year windows meant we had to decide how to handle annual data before we could compare anything. Keeping `n_years` columns and leaving gaps blank worked better than filling them in, because we can always see how much each value is based on. Flagging the `<2.5` values instead of blanking them kept many low-hunger countries in the data. Agreeing on column names early (`iso3`, `year`) and writing one script per step let us work in parallel and put everything together later. We also learned to check our assumptions: we thought the SDG data ended in 2020, but it actually runs to 2023.

**Limitations.** This is an observational, country-level analysis, so it can show associations but not that income or undernourishment causes changes in maternal mortality. GDP and undernourishment are national averages that hide differences within a country. Both undernourishment and maternal mortality are modelled estimates, and the maternal mortality ones are less certain where death registration is weak. Averaging three years smooths out short-term changes. Countries with no data, mostly small islands and territories, are left out, so our results may not apply to them. The Cook Islands is also an extreme outlier in maternal mortality and could affect the results.

**Future work.**
- **Add more indicators.** Health spending, female education, skilled birth attendance and poverty would help separate the effects of income and food insecurity.
- **Try panel methods.** Models with country fixed effects would use only change over time within each country, and lagged predictors could test whether undernourishment or GDP today relates to maternal mortality later.
- **Use the uncertainty bounds.** The cleaned SDG file has `mmr_lower` and `mmr_upper`, but we didn't carry them into the integrated table. Using them would let us weight by uncertainty and check whether outliers like the Cook Islands change the results.
- **Test the `<2.5` choice.** We store these values as 2.5. A censored-data model, or a check using values between 0 and 2.5, would show whether that matters.
- **Handle missing data more carefully.** Multiple imputation, or using `n_years` as a weight or filter, would show how sensitive the results are to incomplete windows.
- **Cover more countries.** Finding other sources for places that didn't match (Taiwan, Kosovo, the Channel Islands) would add countries, and newer SDG releases would extend the overlap with FAOSTAT.
- **Adjust GDP for inflation and price levels.** GDP per capita in current US dollars rises partly because of inflation. Constant-dollar or purchasing-power-parity GDP from the same World Bank database would make comparisons across years and countries fairer.
- **Model the curved relationships.** Our Pearson correlations were much weaker than the Spearman ones because the relationships with GDP are curved. Using log GDP, or a regression with controls, would describe them better than a straight line.
- **Add automated tests.** Simple checks, such as the row count staying at 4,872 and keys staying unique, would make the pipeline easier to maintain when sources update.

## Challenges

Throughout our project, we encountered several challenges related to collecting, cleaning, and integrating data from three different international organizations. Although the datasets contained information relevant to our research questions, differences in their formats, country identifiers, reporting periods, and missing values made the integration process more complicated than expected.

**Different Country Identifiers**

One of our first challenges was matching countries across the datasets. The original United Nations maternal mortality dataset used internal geographic identifiers without country names, making it difficult to connect the data with the World Bank and FAOSTAT datasets.

To address this issue, we obtained a new version of the UN dataset containing standard country identifiers and names. We then standardized the country codes into ISO3 format. We also discovered that FAOSTAT's combined China category included multiple geographic areas, so we used the separate mainland China entry to maintain consistency.

**Large Dataset Files**

Another challenge involved the size of the World Bank dataset. The original World Development Indicators download was approximately 198 MB, which exceeded the GitHub file size limit specified in our project requirements.

Instead of downloading the entire dataset, we modified our acquisition process to download only the GDP per capita indicator. This reduced the file size and made it easier to store the data in GitHub while still providing the information needed for our research.

**Non-Numeric and Missing Values**

FAOSTAT presented another challenge because some undernourishment values were recorded as "<2.5" rather than exact numbers. These values could not be used directly in numerical calculations.

We addressed this by storing the values as 2.5 and adding a flag column to identify observations originally reported as below 2.5%. This allowed us to retain the information without treating the reported threshold as an exact measurement.

Missing data also presented difficulties. Our integrated dataset contained 4,872 records, but only 3,915 had complete values for all three indicators. Instead of filling missing observations with assumptions, we preserved them as missing and documented their frequency.

**Differences in Reporting Periods**

One of the most significant challenges was aligning the time periods across datasets. FAOSTAT reports undernourishment using three-year averages, while the World Bank and United Nations report annual observations.

To make the datasets comparable, we assigned each FAOSTAT window its middle year and calculated three-year averages for the corresponding GDP and maternal mortality observations. We also created columns recording how many annual values contributed to each average.

This was especially important because the maternal mortality dataset only contained annual observations through 2023. As a result, some of the latest reporting windows contained incomplete averages.

**Reproducibility**

We also needed to make sure our project could be reproduced by someone unfamiliar with our work. This required organizing our code into separate Python scripts for acquisition, quality assessment, cleaning, integration, and analysis. We documented our process and used consistent file paths so the workflow could be executed from the project repository.

**Takeaways**

Overall, these challenges demonstrated the importance of data quality, consistent formatting, and clear documentation. Addressing these issues helped us create a more reliable integrated dataset and better understand the limitations of our final analysis.

## Reproducing

You need Git and Python 3.12 or newer. All raw data files are in the repository, so the workflow doesn't download any data; internet access is only needed to install the Python packages. On Windows, run the commands in Git Bash.

1. Clone the repository and check out the final release:
   ```bash
   git clone https://github.com/aeliaw2/LAFA
   cd LAFA
   git checkout final-project
   ```
2. Create and activate a virtual environment, so that `python` and `pip` point to the right Python:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   On Windows (Git Bash), the second line is `source .venv/Scripts/activate`.
3. Run the whole workflow from the project root:
   ```bash
   bash run_all.sh
   ```

[`run_all.sh`](run_all.sh) installs the exact package versions in [`requirements.txt`](requirements.txt), then runs every script in order: acquire, assess and clean for each of the three datasets, then integration, the post-integration quality check and the analysis. It uses relative paths, so it runs without editing anything. The full list of installed packages from our final run is in [`pip_freeze.txt`](pip_freeze.txt).

**What you should get** (the same files as in the repository):

| Where | What |
|---|---|
| [`data/raw/`](data/raw/) | The three raw downloads, each checked against its saved `.sha256` checksum |
| [`data/cleaned/`](data/cleaned/) | `faostat_undernourishment.csv`, `sdg_maternal_mortality.csv` and `wdi_gdp_per_capita.csv` |
| [`data/integrated/integrated.csv`](data/integrated/integrated.csv) | The combined table (4,872 rows) |
| [`reports/`](reports/) | Quality reports for each dataset, `integrated_quality.txt`, `integration_log.txt` and `analysis_results.txt` |
| [`figures/`](figures/) | The three scatterplots |

**Re-downloading the data:** each acquire script downloads its data only if the raw file is missing. To fetch fresh data from the sources, delete a raw file and its `.sha256` file and rerun. This needs access to the FAO, UN and World Bank websites, and the results may change if a source has published an update since our download.

## References

Food and Agriculture Organization of the United Nations. (2026). *FAOSTAT: Suite of Food Security Indicators* [Data set]. FAOSTAT. https://www.fao.org/faostat/en/#data/FS

Harris, C. R., Millman, K. J., van der Walt, S. J., et al. (2020). Array programming with NumPy. *Nature, 585*, 357–362. https://doi.org/10.1038/s41586-020-2649-2

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55

McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61. https://doi.org/10.25080/Majora-92bf1922-00a

*pycountry* (Version 26.2.16) [Computer software]. Python Package Index. https://pypi.org/project/pycountry/

Python Software Foundation. *Python* (Version 3.12 or newer) [Computer software]. https://www.python.org/

*Requests: HTTP for Humans* (Version 2.34.2) [Computer software]. Python Software Foundation. https://requests.readthedocs.io/

United Nations Statistics Division. (2026). *SDG indicator 3.1.1: Maternal mortality ratio (SH_STA_MORT)* [Data set]. United Nations Global SDG Indicators Database. https://unstats.un.org/sdgs/dataportal

Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272. https://doi.org/10.1038/s41592-019-0686-2

World Bank. (2026). *World Development Indicators* [Data set]. World Bank. https://databank.worldbank.org/source/world-development-indicators
