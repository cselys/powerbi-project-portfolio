# Roadmap

Rule for every item: it is done only when it runs in Power BI Desktop and its output validates against independently calculated values. Code that has not run stays on this list, not in the README.

## v2 — Power Query cleaning (raw -> clean)

- M queries in `power-query/`, one per table, starting from `data/raw/`
- Trim/clean text, uppercase keys, mapping tables for department and status, explicit types and date parsing (never locale-dependent)
- Dedupe on business keys; anti-join checks for orphan project/person IDs
- A quarantine query that keeps rejected rows with the reason, instead of dropping them silently
- Acceptance: cleaned output matches `data/clean/` row for row, except documented differences

## v3 — Harder DAX

- Earned value done properly: PV, EV, AC, CPI, SPI, and EAC variants (CPI-only, CPI x SPI), with the assumptions stated
- Time intelligence: month-to-date and year-to-date actuals, prior-period comparison, rolling 3-month burn rate
- Context-transition exercises: rank projects by forecast overrun within department, top-N with "Other", share of portfolio
- Disconnected what-if table: completion or cost-efficiency shift and its effect on EAC
- Dynamic RLS with a user-to-department bridge table and `USERPRINCIPALNAME()` (Desktop-verifiable part only)
- Acceptance per measure: validation query plus expected values computed outside Power BI

## Later, if useful

- SQL staging version of the same cleaning (staging tables, key and uniqueness tests, conformed dimensions and facts)
- Field parameters for switching the Executive page between budget, schedule, and resource views
- Screenshots and a short walkthrough video; the .pbix attached to a GitHub Release rather than committed, since the binary does not diff
