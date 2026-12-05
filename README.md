# Economic Development, Food Insecurity, and Maternal Mortality Across Countries

<!--
FINAL PROJECT REPORT (Milestone 4, due Dec 7). Comments like this one don't show on GitHub.
How we edit this file without merge conflicts:
  1. Pull (Fetch origin) before you start.
  2. Write only in your own sections (owner and word limit are in the comment under each heading).
  3. Commit and push small changes often.
Every dataset, script, result or figure you mention must be a link to the file, e.g. [`scripts/clean_faostat.py`](scripts/clean_faostat.py).
Delete these comments before the final release.
-->

## Contributors

<!-- Each person writes their own bullet: name, then what you did (this doubles as our contribution statement). -->

- **Abigail Liaw**: FAOSTAT and UN SDG data pipelines (acquisition, quality assessment, cleaning), project coordination, README editing.
- **Hamza Ahmed**: Developed the Python data analysis script, generated visualizations examining relationships between GDP per capita, undernourishment, and maternal mortality, and wrote the Summary, Findings, and Challenges sections of the final README.
- **Olusegun Fajinmi**:
- **Shannon Ahn**:

## Summary

<!-- Owner: Hamza. 500–600 words. Motivation, research questions, approach, the data lifecycle model we follow (Data Science Pipeline), and the main findings. Write this last. -->
Our project examines how economic development and food insecurity are associated with maternal mortality across countries. We wanted to understand whether countries with higher GDP per capita tend to have lower maternal mortality rates, whether countries experiencing more undernourishment tend to have higher maternal mortality, and how these indicators have changed over time. These questions are important because economic conditions and access to food can be closely related to very serious health outcomes. Our goal was to identify patterns in the available data rather than prove that one factor directly causes another.

Throughout our project, We used three datasets from reliable international organizations. The World Bank's World Development Indicators provided GDP per capita in current US dollars. FAOSTAT's Suite of Food Security Indicators provided the prevalence of undernourishment, which measures the percentage of the population without sufficient dietary energy. The United Nations Global SDG Database provided maternal mortality ratios, measured as maternal deaths per 100,000 live births. Together, these datasets allowed us to compare economic development, food insecurity, and maternal health across countries.

A major focus of our project was preparing and combining these datasets. Since each source uses different formats, country identifiers, and reporting periods, we needed to clean and standardize the information before analyzing it. We converted country identifiers into ISO3 codes, removed regional groups that could cause inconsistencies, and kept missing values blank rather than filling them with assumptions. FAOSTAT also reports undernourishment in three-year averages, so we calculated corresponding averages for the annual GDP and maternal mortality data. We tracked how many years contributed to each average to identify incomplete observations.

After integration, our final dataset contained 4,872 records representing 203 countries across 24 three-year reporting periods. Of these records, 3,915 contained values for all three indicators. We assessed data quality by checking accuracy, completeness, timeliness, and consistency. The assessment found no duplicate country-year records, negative indicator values, or unrecognized ISO3 country codes.

Our analysis used Python to generate scatterplots and calculate Pearson and Spearman correlations between the indicators. GDP per capita had a negative relationship with undernourishment (Pearson correlation of -0.416) and maternal mortality (-0.378). Undernourishment had a positive relationship with maternal mortality (0.643). These results suggest that countries with higher incomes generally experience lower levels of food insecurity and maternal mortality, while countries with greater food insecurity often experience higher maternal mortality.

However, our results have several limitations. Some countries had missing observations, and the latest reporting periods did not contain complete maternal mortality data. Additionally, the same countries appeared across multiple overlapping periods, meaning observations were not fully independent. Our analysis identifies associations but does not establish direct relationships.

Overall, our project demonstrates how data from multiple sources can be cleaned, standardized, and integrated to investigate important global issues. By documenting each step and creating a reproducible Python workflow, we aimed to make our analysis transparent and reliable. Our findings highlight meaningful relationships between economic development, food security, and maternal health while focussing on proper data curation.

## Data profile

<!-- Whole section: max 2,000 words. For each dataset: structure, content, characteristics, file locations (links), ethical/legal constraints, and how it relates to the research questions. -->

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

<!-- Owner: Olusegun. Same structure as the FAOSTAT section. -->

### UN SDG Database: Maternal mortality ratio

- **Source:** United Nations Statistics Division, Global SDG Indicators Database, indicator 3.1.1, series SH_STA_MORT. The estimates are produced by the UN Maternal Mortality Estimation Inter-Agency Group (WHO, UNICEF, UNFPA, the World Bank Group and UN DESA Population Division).
- **Raw file:** [`data/raw/sdg_maternal_mortality.json`](data/raw/sdg_maternal_mortality.json) with its SHA-256 checksum [`sdg_maternal_mortality.json.sha256`](data/raw/sdg_maternal_mortality.json.sha256), downloaded by [`scripts/acquire_sdg.py`](scripts/acquire_sdg.py)
- **Cleaned file:** [`data/cleaned/sdg_maternal_mortality.csv`](data/cleaned/sdg_maternal_mortality.csv)

The data come from the SDG API, which returns records in pages; [`acquire_sdg.py`](scripts/acquire_sdg.py) requests every page and saves all records in one JSON file. The file is semi-structured: a list of records, each with nested fields. The fields we use are `geoAreaCode` (M49 code, stored without leading zeros, e.g. "4" for Afghanistan), `geoAreaName`, `timePeriodStart` (the year, stored as a decimal such as 2015.0), `value` (the maternal mortality ratio, stored as text), `lowerBound` and `upperBound` (the uncertainty range of each estimate), `attributes.Units`, `attributes.Nature` (M = modelled estimate) and `dimensions.Reporting Type`.

The maternal mortality ratio is the number of maternal deaths per 100,000 live births. The download has 5,640 records covering 235 areas (195 countries and 40 regions or aggregates, such as World, Sub-Saharan Africa and Small island developing States) and 24 years, from 2000 to 2023. Every country value is a modelled estimate (Nature "M"); the 960 records with Nature "N" are exactly the 40 regions and aggregates (40 × 24 years). After cleaning, the file has one row per country and year (195 countries × 24 years = 4,680 rows).

**Relation to the research questions:** maternal mortality is the outcome in all three research questions.

**Ethical and legal constraints:** the data are published under the UN Statistics Division's terms of use for UNdata and SDG data, which allow reuse with attribution. We cite the source and state our changes. The values are modelled estimates with wide uncertainty ranges in countries with weak death registration, so we keep the bounds and avoid over-interpreting small differences between countries. The data are national and regional aggregates, so they contain no personal information.

### Storage and organization

<!-- Owner: Olusegun. Folder structure (data/raw, data/cleaned, data/integrated, scripts, reports, figures, docs), naming conventions, file formats (zip/CSV, JSON, CSV). -->

## Data quality

<!-- Whole section: 500–1,000 words. Must cover accuracy, completeness, timeliness and consistency, before AND after integration. -->

### Before integration

#### FAOSTAT

Full results: [`reports/faostat_quality.txt`](reports/faostat_quality.txt), produced by [`scripts/assess_faostat.py`](scripts/assess_faostat.py).

- **Accuracy:** all numeric values are within the valid 0–100% range (2.5% to 72.5%), but 1,452 values are the text "<2.5". Every value is a modelled FAO estimate (flag E), not a direct measurement.
- **Completeness:** 882 of 5,904 values (14.9%) are missing, all flagged O. 34 of the 203 countries have no values at all, mostly small states and territories such as Andorra, Nauru and Singapore. In each window, 166–168 countries have a value.
- **Timeliness:** 24 windows from 2000–2002 to 2023–2025; the latest window ends in 2025.
- **Consistency:** one unit (%), every period in "YYYY-YYYY" format and exactly three years long, no duplicate country-window rows, and every missing value has flag O. All 5,904 M49 codes carry a leading apostrophe, so they don't match other sources until it is removed.

#### World Bank WDI

<!-- Owner: Olusegun. Summarize reports/wdi_quality.txt with the same four bullets. -->

#### UN SDG

Full results: [`reports/sdg_quality.txt`](reports/sdg_quality.txt), produced by [`scripts/assess_sdg.py`](scripts/assess_sdg.py).

- **Accuracy:** all 5,640 values are numeric and none is negative. Country values range from 0.1 to 1,661.5 deaths per 100,000 live births, and the highest values (South Sudan and the Central African Republic) are plausible for countries with very high maternal mortality. Every country value is a modelled estimate with lower and upper bounds, and no value falls outside its own bounds.
- **Completeness:** every field is filled in for every record, and all 195 countries have a value in all 24 years (4,680 of 4,680 country-years). The 195 countries are 195 of the 249 countries and territories in ISO 3166.
- **Timeliness:** 24 years from 2000 to 2023. Because FAOSTAT's windows run to 2023–2025, the 2022–2024 window can average only two years of maternal mortality and the 2023–2025 window only one.
- **Consistency:** one series, one unit (per 100,000 live births), one reporting type (global estimates), whole-number years, no duplicate area-years, and each code always has the same name. 46 of the 235 M49 codes are stored without leading zeros ("4" instead of "004"), so they don't match FAOSTAT's codes until they are padded.

#### Why integration is feasible

<!-- Owner: Shannon. Shared keys (ISO3 after conversion, year/window), overlapping years, how many countries are in all three. -->

### After integration

<!-- Owner: Shannon. Summarize reports/integrated_quality.txt: the four dimensions, plus evidence that the join worked (match rates, unmatched countries, n_years). -->

## Data cleaning

<!-- Whole section: max 1,000 words. Each operation and the quality issue it fixes. -->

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

<!-- Owner: Olusegun. -->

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

<!-- Owner: Shannon. How the cleaned datasets are joined: ISO3 + middle year, 3-year averages of annual data, n_years columns, left join onto FAOSTAT's grid. Link scripts/integrate.py, data/integrated/integrated.csv and the integration diagram. -->

## Findings

<!-- Owner: Hamza. ~500 words. Numeric results (e.g., correlations) and at least one visualization embedded from figures/, e.g. ![GDP vs maternal mortality](figures/gdp_vs_mmr.png). -->

After cleaning and integrating our three datasets, we analyzed the relationships between GDP per capita, undernourishment, and maternal mortality across countries. Our final dataset contained 4,872 records from 203 countries, with 3,915 records containing complete information for all three indicators. We used Python to generate three scatterplots and calculate Pearson and Spearman correlations. Pearson correlation measures the strength of a linear relationship, while Spearman correlation measures how consistently two variables move together in rank order.

GDP per Capita and Undernourishment

Our first analysis examined whether countries with higher GDP per capita tend to experience less undernourishment. Using 3,963 paired observations, we found a Pearson correlation of -0.416 and a Spearman correlation of -0.813. These results indicate a negative relationship between economic development and food insecurity.

Countries with higher GDP per capita generally had lower percentages of undernourished populations. However, the relationship was not perfectly linear, suggesting that economic development alone does not explain differences in food security. Other factors, such as food distribution, agricultural conditions, and government policies, may also influence undernourishment.



GDP per Capita and Maternal Mortality

Our second analysis compared GDP per capita with maternal mortality ratios. Using 4,549 paired observations, we found a Pearson correlation of -0.378 and a Spearman correlation of -0.808.

These results suggest that higher-income countries generally experience lower maternal mortality rates. Countries with greater economic resources may have better access to health care, medical facilities, and maternal health services. However, our analysis did not directly measure these factors, so we cannot determine whether they explain the observed relationship. The differences between countries also show that income is not the only factor associated with maternal mortality.



Undernourishment and Maternal Mortality

Our third analysis examined the relationship between undernourishment and maternal mortality. Using 3,942 paired observations, we found a Pearson correlation of 0.643 and a Spearman correlation of 0.821.

This was the strongest positive relationship among our comparisons. Countries experiencing higher levels of undernourishment generally also experienced higher maternal mortality ratios. This suggests that food insecurity and maternal health outcomes are closely related to one another. However, other conditions, including economic inequality and access to health care, could influence both indicators.



Overall Findings

Overall, our findings support the general patterns we expected to observe. GDP per capita was negatively associated with both undernourishment and maternal mortality, while undernourishment was positively associated with maternal mortality.

We also identified important limitations in the data. Approximately 17.6% of undernourishment values, 3.2% of GDP values, and 4.9% of maternal mortality values were missing. Some reporting periods also contained incomplete annual observations. Additionally, countries appeared in multiple overlapping three-year windows, meaning the observations were not entirely independent of one another.


## Future work

<!-- Owner: Shannon. 500–1,000 words. Lessons learned and possible future work. -->

## Challenges

<!-- Owner: Hamza. ~500 words. The main challenges and how we handled them. -->

## Reproducing

<!-- Owner: Olusegun. Exact steps from a fresh clone: git clone, check out the final-project release, Python version, pip install -r requirements.txt, bash run_all.sh, and which outputs to expect where. Mention that the SDG and WDI downloads need internet access. -->

## References

<!-- Owner: Olusegun (everyone sends their citations). Every dataset and every software package used: pandas, requests, pycountry, matplotlib, ... -->

Food and Agriculture Organization of the United Nations. (2026). *FAOSTAT: Suite of Food Security Indicators* [Data set]. FAOSTAT. https://www.fao.org/faostat/en/#data/FS

United Nations Statistics Division. (2026). *SDG indicator 3.1.1: Maternal mortality ratio (SH_STA_MORT)* [Data set]. United Nations Global SDG Indicators Database. https://unstats.un.org/sdgs/dataportal

World Bank. (2026). *World Development Indicators* [Data set]. World Bank. https://databank.worldbank.org/source/world-development-indicators
