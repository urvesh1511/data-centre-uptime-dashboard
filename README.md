# Data Centre Uptime Dashboard

A sample-data analysis dashboard for data-centre operations. It takes
daily monitoring readings (temperature, humidity, power load and alarm
status) for two sample sites, computes uptime KPIs with pandas, and
generates trend and alarm charts with matplotlib.

Built as a portfolio project demonstrating monitoring-data analysis,
KPI reporting and charting for data-centre operations leadership roles.

> **Disclaimer:** all data in this repository is fictional sample data
> created for demonstration purposes. Site names (YYC-DC1, YYC-DC2),
> equipment IDs and readings are invented. Nothing here describes a
> real facility, employer, client, or incident.

## Project structure

```
data-centre-uptime-dashboard/
├── README.md            # This file
├── analyze.py           # Cleans and analyses the data, prints KPIs, builds charts
├── sample_data.csv      # 540 daily readings, 1–30 Nov 2026, 2 sites, 9 equipment units
├── REPORT.md            # One-page findings report (KPIs, charts, observations)
├── requirements.txt     # pandas, matplotlib
└── charts/              # Generated PNG charts (created by analyze.py)
    ├── temperature_trend.png
    ├── alarm_counts.png
    ├── equipment_downtime.png
    └── equipment_load.png
```

## Sample data

`sample_data.csv` has 540 rows (one daily reading per equipment unit)
covering 1–30 November 2026, with these columns:

| Column | Description |
| --- | --- |
| `date` | Reading date (YYYY-MM-DD) |
| `site` | Sample site: `YYC-DC1` or `YYC-DC2` |
| `equipment` | Unit ID: UPS-A/B, CH-01/02, CRAC-1/2, GEN-1, PDU-A/B |
| `temperature` | Temperature in °C |
| `humidity` | Relative humidity in % |
| `power_load` | Power load in % of rated capacity |
| `alarm_status` | `Normal`, or `High Temperature` / `High Humidity` / `High Load` |

Most readings are normal. Eight realistic alarm events are included
(3 high temperature, 3 high load, 2 high humidity), spread across both
sites and six different units.

## How to use it

```bash
pip install -r requirements.txt
python3 analyze.py
```

This prints the KPI summary to the terminal and writes four charts to
`charts/`. Options:

```bash
python3 analyze.py --input sample_data.csv --out charts
```

## What it computes

- **Uptime %** — share of readings with no alarm (98.52% in the sample)
- **Total alarms** — count and breakdown by site and by type
- **Average temperature / humidity / power load**
- **Highest-load equipment** — by average power load
- **Highest temperature** — value, unit, site and date

Charts produced:

1. **Temperature trend** — daily average temperature per site, with the
   27 °C high-temperature threshold marked.
2. **Alarm counts** — alarms by equipment type and site.
3. **Equipment downtime** — estimated downtime hours per unit
   (2 hours assumed per alarm reading; see `REPORT.md`).
4. **Equipment load** — average power load per unit, with the 90%
   high-load threshold marked.

## Findings

See [REPORT.md](REPORT.md) for the full findings report: KPIs, what
each chart shows, observations and recommendations. Headline results
for the sample month: 98.52% uptime, 8 alarms, 23.01 °C average
temperature, UPS-A the highest-load unit (62.26% average).

## Requirements

- Python 3.9+
- pandas >= 2.0
- matplotlib >= 3.7
