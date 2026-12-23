# market-calendar-gaps

Compare bar-start timestamps with explicitly supplied exchange sessions and report missing ranges.

## Why use it

Feed verified offset-aware session open/close times and interval_seconds; bars are expected at open plus interval multiples, strictly before close, with a final partial bar allowed. Adjacent non-overlapping sessions and holidays/early closes are respected through the supplied schedule (see https://www.nyse.com/trade/hours-calendars for an example of authoritative schedule). Off-session timestamps and duplicates are reported separately. This does not guess whether an inactive instrument should have bars. Limit of 1,000,000 expected bars per run.

## Run

Python 3.11+; no dependencies or network access. Clone this repository, then run:

```bash
python market_calendar_gaps.py example.json
python -m unittest discover -v
```

Input is a JSON object with the fields in `example.json`. Use `-` for stdin.
Results are JSON; decimal monetary results are emitted as exact decimal strings.
Exit status: 0 no findings, 1 audit findings (inspect the `issues` array), 2 invalid input.
Import `audit(data)` for the same functionality as the CLI.

Synthetic input only; use authorized sources and verify conventions against the vendor or issuer.
This tool does not supply market data, make trades, or provide investment advice. No warranty.

## License
MIT.
