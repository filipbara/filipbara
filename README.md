# Artsy Analytics Tool

A lightweight analytics app that ingests artist data from an Artsy-style generated API payload, stores time-series snapshots, and produces daily/weekly/monthly rule-based reports.

## What it does

- Collects fresh artist metrics (`followers`, `artworks_for_sale`, `avg_price_usd`) into SQLite.
- Builds period reports (daily, weekly, monthly).
- Triggers basic rules per artist:
  - follower growth > 100 in period
  - average price drops > 20% vs period average
  - no artworks currently for sale

## Quick start

```bash
python -m analytics_tool.cli --payload sample_payload.json --db analytics.db collect
python -m analytics_tool.cli --payload sample_payload.json --db analytics.db report --period daily
python -m analytics_tool.cli --payload sample_payload.json --db analytics.db report --period weekly
python -m analytics_tool.cli --payload sample_payload.json --db analytics.db report --period monthly
```

## Scheduling recommendations

You can run collection frequently (e.g. hourly), then generate reports on a schedule:

- **Daily report:** every day at 08:00
- **Weekly report:** every Monday at 08:10
- **Monthly report:** first day of month at 08:20

Example `cron` entries:

```cron
0 * * * * cd /path/to/project && python -m analytics_tool.cli --payload /path/to/payload.json --db analytics.db collect
0 8 * * * cd /path/to/project && python -m analytics_tool.cli --payload /path/to/payload.json --db analytics.db report --period daily > reports/daily.txt
10 8 * * 1 cd /path/to/project && python -m analytics_tool.cli --payload /path/to/payload.json --db analytics.db report --period weekly > reports/weekly.txt
20 8 1 * * cd /path/to/project && python -m analytics_tool.cli --payload /path/to/payload.json --db analytics.db report --period monthly > reports/monthly.txt
```

## Notes for production

- Replace `sample_payload.json` + local file provider with real Artsy API calls.
- Add authentication and rate-limit handling around API calls.
- Add richer rules (e.g., sale velocity anomalies, inventory turnover, region/medium breakdown).
- Pipe reports to email/Slack.
