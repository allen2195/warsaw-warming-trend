# Is Warsaw warming? 45 years of daily temperature, 1980-2024

**Headline finding: Warsaw's annual mean temperature rose by about 0.54 °C per decade from 1980 to 2024. The 2015-2024 average (10.15 °C) was 2.10 °C warmer than the 1980s average (8.05 °C), and summers warmed faster than winters.**

## Question

How much has Warsaw's mean annual temperature changed from 1980 to 2024, and is the change driven more by warmer winters or warmer summers?

This is a time series trend and seasonality exercise. The same thinking (trend, seasonal split, rolling average) is what sits behind demand forecasting and planning work.

## Findings

- Annual mean: **+0.54 °C per decade** (linear trend, R² = 0.43). Mean was 8.05 °C in 1980-1989 and 10.15 °C in 2015-2024.
- Summer (Jun-Aug): **+0.74 °C per decade** (R² = 0.63), from 17.32 °C in the 1980s to 20.07 °C in 2015-2024. This is the strongest and clearest trend.
- Winter (Dec-Feb, labelled by the year the winter ends in): **+0.54 °C per decade** (R² = 0.09), from -1.89 °C in the 1980s to 0.91 °C in 2015-2024. Winters are warming on average but vary a lot from year to year, so the trend explains little of the year-to-year movement.
- Warmest year: 2024 (11.46 °C). The five warmest years are all 2018 or later: 2024, 2019, 2023, 2020 and 2018.
- Coldest year: 1987 (6.62 °C).
- Precipitation (secondary check): +17 mm per year per decade, but R² = 0.06, so there is no clear trend in annual totals in this data.

![Annual mean temperature with trend and 5-year rolling mean](charts/annual_mean_trend.png)

![Winter vs summer mean temperature](charts/winter_vs_summer.png)

## Who this is for and what to do with it

Stakeholder question: a city planner, energy planner or retailer in Warsaw asks, are summers and winters actually getting warmer, and should we plan for hotter summers?

Recommendation:
- Plan for hotter summers first. Summer warming is the clearest signal at +0.74 °C per decade, so cooling demand, heat planning and summer stock should assume summers about 2.75 °C warmer than in the 1980s, not the old average.
- Do not plan winter on the trend alone. Winters are warmer on average, but year to year variation is large, so keep flexible capacity for cold winters instead of cutting it.
- Use the 5-year rolling mean, not single years, for planning assumptions. One warm or cold year is weather, the rolling mean is the planning signal.
- The same trend plus seasonality split applies directly to demand forecasting: separate the long-term trend from the seasonal pattern before setting a forecast.


## Data

- Source: Open-Meteo Historical Weather API, ERA5 reanalysis. Free, no key needed.
- Docs: https://open-meteo.com/en/docs/historical-weather-api
- Location: Warsaw grid point returned by the API, 52.26713, 20.961182 (requested 52.23, 21.01).
- Coverage: daily mean, max and min temperature and precipitation sum, 1980-01-01 to 2024-12-31. That is 16,437 days, with 0 missing mean temperature values.
- Complete years only (1980-2024) are used for the headline trend. ERA5 runs a few days behind real time, so a partial current year would distort the last point.
- Honest limitation: ERA5 is reanalysis, meaning modelled from observations, not raw station readings. It is good for a long consistent trend at one grid point, but it is not the same as an official station record.

## Method

1. Fetch the daily CSV from the Open-Meteo archive API and save it raw under `data/`, so the run is reproducible.
2. Parse dates, strip units from column names, and check the row count against the expected number of days.
3. Aggregate to annual mean temperature, winter (Dec-Feb) and summer (Jun-Aug) means, and annual precipitation totals.
4. Fit a simple linear trend to each series and report the slope per decade with R², plus a 5-year rolling mean to smooth year-to-year noise.
5. Compare decade averages (1980s vs 2015-2024) as a plain-language check on the trend line.

Full annual numbers are in `data/annual_summary.csv`.

## How to run

```bash
pip install pandas numpy matplotlib requests
python analysis.py
```

The script downloads the data on first run (or reuses the cached CSV in `data/`), prints the findings, and writes the two charts to `charts/`.

## Skills shown

Python (pandas, NumPy, matplotlib), working with a public API, data quality checks, time series aggregation, trend and seasonality analysis, and writing findings with limitations stated plainly.
