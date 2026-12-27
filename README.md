# India Job Market Data Pipeline
> Sample-data portfolio project by Ayush Kumar. Data in `data/` is clearly sample/realistic dummy data — replace it with real collected data before claiming production numbers.

## Problem
Freshers don't know which skills companies actually ask for, in which cities, at what salary. This pipeline turns job postings into skill-demand and salary analytics.
## Architecture
```
sample_jobs.csv -> pandas ETL (clean/dedupe/split skills) -> SQLite star schema -> SQL analysis -> output CSVs -> Power BI
```
## Tables
- `fact_jobs` one row per job
- `dim_company`, `dim_city`, `dim_skill`
- `bridge_job_skill` many-to-many job<->skill
## How to run
```bash
pip install -r requirements.txt
python etl.py
```
Outputs land in `output/*.csv`; database file is created next to `etl.py`. SQL in `analysis_queries.sql` (SQLite syntax; MySQL notes inline) and `mysql_schema.sql`.
## What the ETL does
Extract CSV -> clean (dedupe by id, trim text, parse dates/numbers, handle missing values) -> transform (derived columns, split multi-value fields into bridge tables) -> load star schema -> run analysis queries -> export summary CSVs for Power BI/Excel.
## 60-second interview explanation
"I built this during my own job hunt. Postings come as CSV, pandas cleans duplicates, trims city names, parses dates and fills missing salary with the median. Skills are split into a bridge table so one job can have many skills. Data loads into a star schema, then SQL answers: top skills with JOIN and GROUP BY, salary by city with HAVING, fresher roles with a CTE, best job per city with ROW_NUMBER, and monthly trend with LAG. Outputs feed a Power BI dashboard."
## Resume bullet (use only after you can explain it)
- Built ETL pipeline (Python pandas, SQL) processing job postings into a star schema; analysed skill demand, fresher-friendly roles and salary by city using CTEs and window functions.
## Next steps
Connect a real data source, schedule with Airflow/cron, add data-quality tests, build Power BI dashboard from `output/` CSVs.
