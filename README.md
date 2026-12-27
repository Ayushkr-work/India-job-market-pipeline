# India Job Market Data Pipeline

ETL pipeline by Ayush Kumar analysing Indian tech job postings to help freshers learn the skills companies actually ask for.

## Data source
- Kaggle: [India Tech Job Market 2026 — 23k records](https://www.kaggle.com/datasets/shree0910/india-tech-job-market-2026-23k-records)
- **23,201 job postings**, of which **4,182 are fresher-friendly**
- The large Kaggle CSV is not committed to this repo; download it from Kaggle and place it in the project folder. A small sample file in `data/` lets you test the pipeline quickly.

## Problem
Freshers apply blindly. They do not know which skills companies ask for most, which roles accept freshers, or which cities pay more.

## Architecture
```
Kaggle CSV -> pandas ETL (clean / dedupe / fresher filter / split skills)
           -> SQLite star schema (fact_jobs + dimensions + bridge_job_skill)
           -> SQL analysis (JOIN, GROUP BY/HAVING, CTE, ROW_NUMBER, LAG)
           -> output CSVs -> Power BI dashboard (in progress)
```

## Cleaning steps
- Dedupe by `job_id`
- Check missing values (`isna().sum()`); `job_url` had 53 missing
- Filter fresher-friendly jobs (`is_fresher_friendly == True`) → 4,182 rows
- Lowercase and split `skills_required` on commas, explode into one row per skill, trim whitespace
- Salary analysis only where `salary_midpoint_lpa > 0`, and only cities with at least 10 disclosed-salary jobs, so small samples do not mislead the average

## Key findings (fresher-friendly jobs)
Top skills:
| Skill | Jobs |
|---|---:|
| Data analysis | 1,013 |
| Machine learning | 596 |
| Python | 534 |
| SQL | 344 |
| Excel | 206 |

Top fresher roles:
| Role | Jobs |
|---|---:|
| Data Analyst | 1,287 |
| Business Analyst | 804 |
| Data Engineer | 198 |

Average disclosed salary by city (LPA, cities with 10+ disclosed salaries — note: only a small share of postings disclose salary, so treat as indicative):
| City | Avg salary (LPA) |
|---|---:|
| Chennai | 10.96 |
| Mumbai | 10.92 |
| Hyderabad | 10.68 |
| Pune | 9.53 |

## Tables
- `fact_jobs` — one row per job
- `dim_company`, `dim_city`, `dim_skill`
- `bridge_job_skill` — many-to-many job <-> skill

## How to run
```bash
pip install -r requirements.txt
python etl.py
```
Outputs land in `output/*.csv`; the SQLite database file is created next to `etl.py`. SQL is in `analysis_queries.sql` and `mysql_schema.sql`.

## 60-second interview explanation
"I built this during my own job hunt using a Kaggle dataset of 23,201 Indian tech job postings. Pandas cleans duplicates, filters 4,182 fresher-friendly jobs, and splits skills into a bridge table so one job can have many skills. Data loads into a SQLite star schema, then SQL answers: top skills with GROUP BY, salary by city with HAVING to drop small samples, fresher roles with a CTE, and window functions like ROW_NUMBER and LAG. I found Python and SQL are among the most demanded fresher skills. A Power BI dashboard from the output CSVs is next."

## Resume bullet
- Built ETL pipeline (Python pandas, SQL) on 23,201 Kaggle job postings; filtered 4,182 fresher-friendly roles into a star schema and analysed skill demand, roles and salary by city using CTEs and window functions.

## Next steps
- Power BI dashboard from `output/` CSVs (top skills, salary by city, fresher roles)
- Schedule refresh with cron/Airflow, add data-quality tests
