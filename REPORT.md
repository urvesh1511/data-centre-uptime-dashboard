# Data Centre Uptime Dashboard — Findings Report

**Period:** 1–30 November 2026
**Sites:** YYC-DC1, YYC-DC2 (sample sites)
**Scope:** 540 daily readings across 9 equipment units — UPS-A, UPS-B,
CH-01, CH-02, CRAC-1, CRAC-2, GEN-1, PDU-A, PDU-B
**Source:** `sample_data.csv`, analysed with `analyze.py`

> All data in this report is fictional sample data created for portfolio
> purposes. It does not describe any real facility, employer, client, or
> incident.

## Key performance indicators

| KPI | Result |
| --- | --- |
| Uptime (share of readings with no alarm) | **98.52%** |
| Total alarms | **8** |
| Average temperature | **23.01 °C** |
| Average humidity | **47.89%** |
| Average power load | **53.20%** |
| Highest temperature recorded | **29.4 °C** — CRAC-2, YYC-DC1, 5 Nov 2026 |
| Highest-load equipment | **UPS-A** — 62.26% average load |
| Highest single load reading | **96%** — CH-01, YYC-DC2, 9 Nov 2026 |

## What the charts show

### Temperature trends — `charts/temperature_trend.png`

Daily average temperature stayed close to 23 °C at both sites for the
whole month (YYC-DC1: 23.08 °C, YYC-DC2: 22.94 °C), comfortably inside
the normal 20–27 °C operating band. The only excursions above the
27 °C threshold were the three high-temperature alarm events (see
below). There is no warming trend over the month — the two sites track
each other closely, which is what you would expect from two halls
running the same cooling set-points.

### Alarm counts — `charts/alarm_counts.png`

Eight alarms in total, split evenly between the sites (4 at YYC-DC1,
4 at YYC-DC2):

| Alarm type | Count |
| --- | --- |
| High Temperature | 3 |
| High Load | 3 |
| High Humidity | 2 |

By equipment, CRAC-2 is the only unit with more than one alarm (2 —
a high-temperature event on 5 Nov and a high-humidity event on 27 Nov,
both at different sites). Every other alarmed unit — CH-01, CH-02,
CRAC-1, GEN-1, PDU-B and UPS-A — raised exactly one alarm each.

### Equipment downtime — `charts/equipment_downtime.png`

Using the documented assumption of 2 hours of degraded operation per
alarm reading, estimated downtime for the month totals **16 hours**:
CRAC-2 accounts for 4 hours and each of the other six alarmed units
for 2 hours. No unit was out of service for an extended period, and
no alarm repeated on the same unit at the same site, so there is no
evidence of a recurring fault in this sample.

### Equipment load — `charts/equipment_load.png`

Average load across all equipment was 53.20%. UPS-A carries the
highest sustained load at 62.26% on average, followed by the other UPS
and PDU units; the generator (GEN-1) averages the lowest load, as
expected for standby plant. The three high-load alarms (CH-01 at 96%
on 9 Nov, UPS-A at 94% on 12 Nov, PDU-B at 93% on 18 Nov) were
single-day spikes rather than sustained overloads — average loads for
those units stayed well below the 90% threshold.

## Observations

1. **Cooling is stable.** Apart from three isolated high-temperature
   readings (29.4 °C, 28.7 °C and 27.9 °C), temperatures held in the
   low 20s all month at both sites.
2. **Alarms are isolated, not systemic.** Eight alarms across 540
   readings (1.48%), spread across six different units, two sites and
   three alarm types, with no repeat fault at the same unit and site.
3. **CRAC-2 is the only unit worth a second look.** It is the only
   unit with two alarms, and both were environmental (temperature and
   humidity). In a real facility this would prompt a check of its
   sensors, filters and damper operation.
4. **Load headroom is comfortable.** Even the highest sustained
   average load (UPS-A, 62.26%) leaves roughly a third of capacity in
   reserve, and the high-load alarms were one-day peaks.
5. **The two sites behave alike.** Average temperature, humidity and
   load differ by less than 0.2 °C / 0.3% / 0.2% between YYC-DC1 and
   YYC-DC2, so neither site is an outlier.

## Recommendations

- **Inspect CRAC-2** at both sites at the next planned maintenance
  window — two environmental alarms in one month justify a sensor
  calibration and airflow check, even though neither event repeated.
- **Review the load peaks on CH-01, UPS-A and PDU-B** (9, 12 and
  18 Nov) against the change log for those days to confirm each spike
  had a known cause, such as a load transfer or a test.
- **Keep the current monitoring cadence.** One daily reading per unit
  was enough to catch every excursion in this sample, but adding
  continuous trending on CRAC units would catch a developing cooling
  issue earlier than a daily snapshot.
- **Trend UPS-A load** over the next quarter: it is the most heavily
  loaded unit, and if its average keeps rising it should be first in
  line for a capacity review.

## Method and assumptions

- One row in `sample_data.csv` = one daily reading for one unit.
- Uptime % = share of readings with `alarm_status == "Normal"`.
- Estimated downtime = 2 hours per alarm reading (sample assumption,
  used only for the downtime chart).
- Thresholds: temperature > 27 °C, humidity > 65%, power load > 90%.
- Reproduce these results with: `python3 analyze.py`
