"""Is Warsaw warming? 45 years of daily temperature, 1980-2024.

Data: Open-Meteo Historical Weather API (ERA5 reanalysis), free, no key.
Docs: https://open-meteo.com/en/docs/historical-weather-api

Run: python analysis.py
Outputs: data/warsaw_daily_1980_2024.csv, charts/*.png, results printed.
"""
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

BASE = Path(__file__).parent
DATA = BASE / "data" / "warsaw_daily_1980_2024.csv"
CHARTS = BASE / "charts"

URL = (
    "https://archive-api.open-meteo.com/v1/archive"
    "?latitude=52.23&longitude=21.01"
    "&start_date=1980-01-01&end_date=2024-12-31"
    "&daily=temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum"
    "&timezone=Europe%2FWarsaw&format=csv"
)


def fetch():
    if DATA.exists():
        print(f"Using cached {DATA}")
        return
    DATA.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(URL, timeout=120)
    resp.raise_for_status()
    DATA.write_bytes(resp.content)
    print(f"Saved {DATA} ({len(resp.content)} bytes)")


def load():
    # Open-Meteo CSV has a few metadata lines before the header row starting with "time".
    lines = DATA.read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("time,"))
    df = pd.read_csv(io.StringIO("\n".join(lines[start:])))
    df.columns = [c.split(" (")[0].strip() for c in df.columns]  # drop units, e.g. "(°C)"
    df["time"] = pd.to_datetime(df["time"])
    df = df.rename(columns={"time": "date"})
    return df


def trend(years, values):
    """Linear trend: slope per decade and R squared."""
    slope, intercept = np.polyfit(years, values, 1)
    pred = slope * years + intercept
    ss_res = ((values - pred) ** 2).sum()
    ss_tot = ((values - values.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot
    return slope * 10, r2


def main():
    fetch()
    CHARTS.mkdir(parents=True, exist_ok=True)
    df = load()
    expected = (pd.Timestamp("2024-12-31") - pd.Timestamp("1980-01-01")).days + 1
    print(f"Rows: {len(df)}  Expected days 1980-2024: {expected}")
    print(f"Missing mean temp days: {df['temperature_2m_mean'].isna().sum()}")
    print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    annual = df.groupby("year").agg(
        mean_temp=("temperature_2m_mean", "mean"),
        precip_total=("precipitation_sum", "sum"),
        days=("date", "count"),
    ).reset_index()
    # Winter labelled by the year it ends in: Dec 2023 belongs to winter 2024.
    w = df[df["month"].isin([12, 1, 2])].copy()
    w["winter_year"] = w["year"] + (w["month"] == 12).astype(int)
    winter = w.groupby("winter_year")["temperature_2m_mean"].agg(["mean", "count"])
    winter = winter[winter["count"] >= 89]["mean"]  # drop incomplete first/last winters
    summer = df[df["month"].isin([6, 7, 8])].groupby("year")["temperature_2m_mean"].mean()
    annual["winter_mean"] = annual["year"].map(winter)
    annual["summer_mean"] = annual["year"].map(summer)
    annual["rolling_5y"] = annual["mean_temp"].rolling(5, center=True).mean()
    annual.to_csv(BASE / "data" / "annual_summary.csv", index=False)

    for col, label in [("mean_temp", "Annual"), ("winter_mean", "Winter (Dec-Feb)"),
                       ("summer_mean", "Summer (Jun-Aug)"), ("precip_total", "Precipitation mm/yr")]:
        s = annual.dropna(subset=[col])
        slope_dec, r2 = trend(s["year"].values.astype(float), s[col].values)
        print(f"{label}: {slope_dec:+.3f} per decade, R2={r2:.3f}, "
              f"1980s mean={s[s.year<1990][col].mean():.2f}, 2015-2024 mean={s[s.year>=2015][col].mean():.2f}")

    warmest = annual.nlargest(5, "mean_temp")[["year", "mean_temp"]]
    coldest = annual.nsmallest(5, "mean_temp")[["year", "mean_temp"]]
    print("Warmest years:\n", warmest.to_string(index=False))
    print("Coldest years:\n", coldest.to_string(index=False))
    print(f"Mean 1980-1989: {annual[annual.year<1990]['mean_temp'].mean():.2f} C")
    print(f"Mean 2015-2024: {annual[annual.year>=2015]['mean_temp'].mean():.2f} C")

    # Chart 1: annual mean, trend, rolling mean
    slope_dec, r2 = trend(annual["year"].values.astype(float), annual["mean_temp"].values)
    fit = np.polyval(np.polyfit(annual["year"], annual["mean_temp"], 1), annual["year"])
    plt.figure(figsize=(10, 5))
    plt.plot(annual["year"], annual["mean_temp"], marker="o", ms=3, alpha=0.6, label="Annual mean")
    plt.plot(annual["year"], annual["rolling_5y"], lw=2.5, label="5-year rolling mean")
    plt.plot(annual["year"], fit, "--", lw=1.5, label=f"Trend: {slope_dec:+.2f} C per decade (R2={r2:.2f})")
    plt.ylabel("Mean temperature (C)"); plt.xlabel("Year")
    plt.title("Warsaw annual mean temperature, 1980-2024 (ERA5 via Open-Meteo)")
    plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
    plt.savefig(CHARTS / "annual_mean_trend.png", dpi=150); plt.close()

    # Chart 2: winter vs summer
    plt.figure(figsize=(10, 5))
    for col, label in [("winter_mean", "Winter (Dec-Feb)"), ("summer_mean", "Summer (Jun-Aug)")]:
        s = annual.dropna(subset=[col])
        sd, r = trend(s["year"].values.astype(float), s[col].values)
        plt.plot(s["year"], s[col], marker="o", ms=3, alpha=0.55, label=f"{label}: {sd:+.2f} C/decade")
        plt.plot(s["year"], np.polyval(np.polyfit(s["year"], s[col], 1), s["year"]), "--", lw=1.2)
    plt.ylabel("Mean temperature (C)"); plt.xlabel("Year")
    plt.title("Warsaw winter vs summer mean temperature, 1980-2024")
    plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
    plt.savefig(CHARTS / "winter_vs_summer.png", dpi=150); plt.close()
    print("Charts saved to", CHARTS)


if __name__ == "__main__":
    main()
