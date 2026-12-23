# Market Calendar Gaps

Checking candle timestamps against an actual session schedule is different from assuming the exchange trades 24 hours a day. Use the sessions you've verified and get the exact expected bar-start timestamps that are missing.

```bash
python market_calendar_gaps.py example.json
# Exit 1: a deliberate missing bar is in the fixture.
```

The example covers 09:00 through 09:03 UTC with one-minute bars. Expected starts are 09:00, 09:01 and 09:02. Only two arrive, so the report identifies 09:01 as `missing_bar`. Bars at the closing timestamp itself are not expected.

### Input and boundaries

Supply `sessions` as nonoverlapping, offset-aware open/close pairs, `interval_seconds`, and `bars` as timestamps. One expected grid per session starts at the opening time. A final partial interval before close is allowed; duplicates and off-grid timestamps are separate findings.

Use a trustworthy exchange calendar, such as the [NYSE schedule](https://www.nyse.com/trade/hours-calendars), to supply actual dates, early closes and holidays. The script omits no-trading dates only when you omit their sessions; it doesn't fetch or infer schedules. Instrument halts and bars absent because nothing traded need source-dependent interpretation. Each run is capped at 1,000,000 expected timestamps.

Python 3.11+, no dependencies. Import `audit(data)` or use `-` for stdin. Exit 0 clean, 1 findings, 2 invalid input.

```bash
python -m unittest discover -v
```

MIT license.
