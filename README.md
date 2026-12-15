# Power BI Project Portfolio

A Power BI project-portfolio report built on deterministic synthetic data: one star-schema semantic model, five report pages, drill-through, and department row-level security.

All data in this repository is synthetic. There is no client data.

## What is built

- **Executive** — projects, completion, budget vs. actual cost, forecast overrun, overdue tasks, department slicer
- **Schedule** — milestones due / on time, milestone achievement, schedule variance by project
- **Resources** — utilization by person, allocated vs. capacity hours, overdue tasks
- **Budget** — budget vs. simple EAC by project, cumulative actual cost by month, cost by category
- **Project Detail** — drill-through to one project's tasks and milestones
- **Row-level security** — a department role (`Production`) verified with View as in Power BI Desktop

![Executive page](screenshots/executive.png)

![Schedule page](screenshots/schedule.png)

![Resources page](screenshots/resources.png)

![Budget page](screenshots/budget.png)

![Project Detail drill-through](screenshots/project-detail.png)

![Star-schema model](screenshots/model.png)

![Row-level security, viewing as Production](screenshots/rls-production.png)

The full five-page export is in [`report.pdf`](report.pdf).

## Data and model

- `dim_project` (18), `dim_person` (24), `dim_date`
- `fact_task` (144), `fact_milestone` (90), `fact_cost` (89), `fact_allocation` (384)
- One-to-many, single-direction relationships from dimensions to facts. `dim_date[date]` connects to `fact_cost[date]` only in v1, so a date slicer does not silently filter tasks and milestones.
- `data/clean/` is the modeled input. `data/raw/` is the same portfolio with documented defects — blanks, stray spacing and case, malformed keys, duplicates, currency-formatted text, and mixed date formats — kept for the Power Query cleaning work in v2.
- `generate_data.py` regenerates both copies deterministically (fixed seed, as-of date 2026-12-14).

## DAX and validation

Measures are in `dax/measures.dax`: weighted completion, earned value, simple EAC and forecast overrun, schedule variance, milestone achievement, overdue tasks, capacity-aware utilization, cumulative cost, and project health.

`dax/validation-query.dax` returns the headline measures in one query. They were checked in Power BI Desktop against independently calculated values in `expected_values.json`:

- 18 projects · budget $2,730,000 · actual cost $1,901,352.24
- completion 59.14% · simple EAC $3,214,749.58
- milestones due 58, on time 28 (48.28%) · overdue tasks 13
- allocated 6,232 h / capacity 7,424 h = utilization 83.94%

Simple EAC is actual cost divided by weighted completion — a "current cost efficiency continues" indicator, not a finance-approved forecast. Utilization covers only person-weeks present in allocations.

## Reproduce

1. Optionally regenerate the data: `python generate_data.py`
2. In Power BI Desktop, load the seven CSVs in `data/clean/` and check types in Power Query (IDs and status as text, dates as date, money and hours numeric).
3. Create the relationships above; mark `dim_date` as the date table.
4. Add the measures from `dax/measures.dax`, then run `dax/validation-query.dax` and compare with `expected_values.json` before building visuals.

## Next

See `docs/ROADMAP.md`: Power Query (M) cleaning from `data/raw/` with a quarantine query, then harder DAX — proper CPI/SPI, time intelligence, rolling windows, ranking, and what-if parameters. Each addition lands only after it runs in Desktop and validates against independent values.

Built and verified in Power BI Desktop; this repository does not claim tenant deployment, gateway refresh, or service-enforced RLS.
