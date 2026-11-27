#!/usr/bin/env python3
"""Data Centre Uptime Dashboard — sample-data analysis.

Reads ``sample_data.csv`` (fictional monitoring readings for two sample
sites), cleans the data, computes uptime KPIs, prints a summary, and
generates charts as PNG files in ``charts/``.

Usage:
    python3 analyze.py [--input sample_data.csv] [--out charts]

Assumptions (documented, sample data only):
  * One row = one daily reading for one piece of equipment.
  * Uptime % = share of readings with alarm_status == "Normal".
  * Each alarm reading is treated as an estimated 2 hours of degraded
    operation for that unit, used only for the downtime chart.
  * Thresholds used to flag readings: temperature > 27 C, humidity > 65 %,
    power load > 90 %.
"""

import argparse
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

TEMP_LIMIT = 27.0
HUMIDITY_LIMIT = 65.0
LOAD_LIMIT = 90.0
ALARM_DOWNTIME_HOURS = 2.0


def load_data(path):
    """Load and clean the monitoring CSV."""
    df = pd.read_csv(path, parse_dates=["date"])
    df.columns = [c.strip().lower() for c in df.columns]
    # Drop rows missing a reading and coerce numeric columns.
    df = df.dropna(subset=["date", "site", "equipment"])
    for col in ("temperature", "humidity", "power_load"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["temperature", "humidity", "power_load"])
    df["alarm_status"] = df["alarm_status"].fillna("Normal").str.strip()
    return df


def compute_kpis(df):
    """Compute the headline KPIs from the cleaned dataframe."""
    total = len(df)
    alarms = df[df["alarm_status"] != "Normal"]
    uptime_pct = 100.0 * (total - len(alarms)) / total if total else 0.0
    avg_temp = df["temperature"].mean()
    avg_humidity = df["humidity"].mean()
    avg_load = df["power_load"].mean()
    load_by_eq = df.groupby("equipment")["power_load"].mean()
    highest_load_eq = load_by_eq.idxmax()
    highest_load_val = load_by_eq.max()
    alarms_by_site = alarms.groupby("site").size().to_dict()
    alarms_by_type = alarms.groupby("alarm_status").size().to_dict()
    max_temp = df["temperature"].max()
    max_temp_row = df.loc[df["temperature"].idxmax()]
    return {
        "total_readings": total,
        "alarm_count": len(alarms),
        "uptime_pct": uptime_pct,
        "avg_temp": avg_temp,
        "avg_humidity": avg_humidity,
        "avg_load": avg_load,
        "max_temp": max_temp,
        "max_temp_site": max_temp_row["site"],
        "max_temp_equipment": max_temp_row["equipment"],
        "max_temp_date": max_temp_row["date"].date().isoformat(),
        "highest_load_equipment": highest_load_eq,
        "highest_load_value": highest_load_val,
        "alarms_by_site": alarms_by_site,
        "alarms_by_type": alarms_by_type,
        "date_range": (df["date"].min().date().isoformat(),
                       df["date"].max().date().isoformat()),
        "sites": sorted(df["site"].unique()),
        "equipment": sorted(df["equipment"].unique()),
    }


def make_charts(df, out_dir):
    """Generate the three dashboard charts and save them as PNGs."""
    os.makedirs(out_dir, exist_ok=True)
    alarms = df[df["alarm_status"] != "Normal"]

    # 1. Temperature trend: daily mean temperature per site.
    daily = df.groupby(["date", "site"])["temperature"].mean().unstack()
    fig, ax = plt.subplots(figsize=(10, 5))
    for site in daily.columns:
        ax.plot(daily.index, daily[site], marker="o", markersize=3,
                label=site)
    ax.axhline(TEMP_LIMIT, color="red", linestyle="--", linewidth=1,
               label=f"High-temp threshold ({TEMP_LIMIT:.0f} C)")
    ax.set_title("Daily Average Temperature by Site — November 2026")
    ax.set_xlabel("Date")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    p1 = os.path.join(out_dir, "temperature_trend.png")
    fig.savefig(p1, dpi=150)
    plt.close(fig)

    # 2. Alarm counts by equipment type and site.
    eq_type = df["equipment"].str.replace(r"-\w+$", "", regex=True)
    alarms = alarms.assign(eq_type=eq_type[alarms.index])
    counts = alarms.groupby(["eq_type", "site"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 5))
    counts.plot(kind="bar", ax=ax)
    ax.set_title("Alarm Counts by Equipment Type and Site")
    ax.set_xlabel("Equipment type")
    ax.set_ylabel("Number of alarms")
    ax.legend(title="Site")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    p2 = os.path.join(out_dir, "alarm_counts.png")
    fig.savefig(p2, dpi=150)
    plt.close(fig)

    # 3. Estimated downtime (hours) by equipment, from alarm readings.
    downtime = (alarms.groupby("equipment").size()
                * ALARM_DOWNTIME_HOURS).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    downtime.plot(kind="bar", ax=ax, color="#c0392b")
    ax.set_title("Estimated Downtime by Equipment "
                 f"({ALARM_DOWNTIME_HOURS:.0f} h per alarm reading)")
    ax.set_xlabel("Equipment")
    ax.set_ylabel("Estimated downtime (hours)")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    p3 = os.path.join(out_dir, "equipment_downtime.png")
    fig.savefig(p3, dpi=150)
    plt.close(fig)

    # 4. Average power load by equipment.
    load_by_eq = df.groupby("equipment")["power_load"].mean().sort_values(
        ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    load_by_eq.plot(kind="bar", ax=ax, color="#2e86c1")
    ax.axhline(LOAD_LIMIT, color="red", linestyle="--", linewidth=1,
               label=f"High-load threshold ({LOAD_LIMIT:.0f} %)")
    ax.set_title("Average Power Load by Equipment")
    ax.set_xlabel("Equipment")
    ax.set_ylabel("Average power load (%)")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    p4 = os.path.join(out_dir, "equipment_load.png")
    fig.savefig(p4, dpi=150)
    plt.close(fig)

    return [p1, p2, p3, p4]


def print_report(kpis):
    """Print the KPI summary to stdout."""
    print("=" * 60)
    print("DATA CENTRE UPTIME DASHBOARD — KPI SUMMARY")
    print("=" * 60)
    print(f"Period:          {kpis['date_range'][0]} to {kpis['date_range'][1]}")
    print(f"Sites:           {', '.join(kpis['sites'])}")
    print(f"Equipment units: {len(kpis['equipment'])} "
          f"({', '.join(kpis['equipment'])})")
    print(f"Total readings:  {kpis['total_readings']}")
    print("-" * 60)
    print(f"Uptime:                {kpis['uptime_pct']:.2f}%")
    print(f"Total alarms:          {kpis['alarm_count']}")
    print(f"Average temperature:   {kpis['avg_temp']:.2f} °C")
    print(f"Average humidity:      {kpis['avg_humidity']:.2f} %")
    print(f"Average power load:    {kpis['avg_load']:.2f} %")
    print(f"Highest temperature:   {kpis['max_temp']:.1f} °C "
          f"({kpis['max_temp_equipment']}, {kpis['max_temp_site']}, "
          f"{kpis['max_temp_date']})")
    print(f"Highest-load equipment: {kpis['highest_load_equipment']} "
          f"(avg {kpis['highest_load_value']:.2f} % load)")
    print("Alarms by site:")
    for site, count in sorted(kpis["alarms_by_site"].items()):
        print(f"  {site}: {count}")
    print("Alarms by type:")
    for alarm, count in sorted(kpis["alarms_by_type"].items()):
        print(f"  {alarm}: {count}")
    print("=" * 60)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analyse sample data-centre monitoring data.")
    parser.add_argument("--input", default="sample_data.csv",
                        help="Input CSV file (default: sample_data.csv)")
    parser.add_argument("--out", default="charts",
                        help="Output directory for PNG charts "
                             "(default: charts)")
    args = parser.parse_args(argv)

    if not os.path.exists(args.input):
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        return 1

    df = load_data(args.input)
    if df.empty:
        print("Error: no usable readings after cleaning.", file=sys.stderr)
        return 1

    kpis = compute_kpis(df)
    print_report(kpis)
    charts = make_charts(df, args.out)
    print("\nCharts written:")
    for path in charts:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
