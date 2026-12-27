"""India Job Market Pipeline: CSV -> pandas clean -> SQLite star schema -> summary CSVs.
Sample data only (data/sample_jobs.csv). Swap the CSV for real collected postings later."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent

def main():
    df = pd.read_csv(ROOT / "data/sample_jobs.csv")
    raw = len(df)
    df = df.drop_duplicates(subset=["job_id"])
    df["city"] = df["city"].astype(str).str.strip()
    df["title"] = df["title"].astype(str).str.strip()
    df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce")
    df = df.dropna(subset=["posted_date"])
    for c in ["salary_min_lpa", "salary_max_lpa"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["salary_mid_lpa"] = df[["salary_min_lpa", "salary_max_lpa"]].mean(axis=1)
    df["salary_mid_lpa"] = df["salary_mid_lpa"].fillna(df["salary_mid_lpa"].median())
    df["is_fresher_friendly"] = (df["experience_min"] == 0).astype(int)

    skills = (df.assign(skill=df["skills"].str.split(";")).explode("skill"))
    skills["skill"] = skills["skill"].str.strip()
    skills = skills[skills["skill"] != ""][["job_id", "skill"]].drop_duplicates()

    conn = sqlite3.connect(ROOT / "job_market.db")
    df.drop(columns=["skills"]).to_sql("fact_jobs", conn, if_exists="replace", index=False)
    skills.to_sql("bridge_job_skill", conn, if_exists="replace", index=False)
    pd.DataFrame({"company": sorted(df.company.unique())}).to_sql("dim_company", conn, if_exists="replace", index=False)
    pd.DataFrame({"city": sorted(df.city.unique())}).to_sql("dim_city", conn, if_exists="replace", index=False)
    pd.DataFrame({"skill": sorted(skills.skill.unique())}).to_sql("dim_skill", conn, if_exists="replace", index=False)

    out = ROOT / "output"; out.mkdir(exist_ok=True)
    queries = {
      "top_skills": """SELECT skill, COUNT(*) AS job_count FROM bridge_job_skill
                       GROUP BY skill ORDER BY job_count DESC""",
      "salary_by_city": """SELECT city, COUNT(*) AS jobs, ROUND(AVG(salary_mid_lpa),2) AS avg_salary_lpa
                           FROM fact_jobs GROUP BY city HAVING COUNT(*) >= 5 ORDER BY avg_salary_lpa DESC""",
      "fresher_by_role": """WITH fresher AS (SELECT * FROM fact_jobs WHERE is_fresher_friendly=1)
                            SELECT title, COUNT(*) AS fresher_jobs, ROUND(AVG(salary_mid_lpa),2) AS avg_salary_lpa
                            FROM fresher GROUP BY title ORDER BY fresher_jobs DESC""",
      "monthly_trend": """WITH monthly AS (SELECT strftime('%Y-%m', posted_date) AS month, COUNT(*) AS jobs
                                           FROM fact_jobs GROUP BY month)
                          SELECT month, jobs, LAG(jobs) OVER (ORDER BY month) AS prev_month_jobs,
                                 jobs - LAG(jobs) OVER (ORDER BY month) AS change_vs_prev
                          FROM monthly ORDER BY month""",
    }
    for name, q in queries.items():
        pd.read_sql(q, conn).to_csv(out / f"{name}.csv", index=False)
    conn.close()
    print(f"raw={raw} clean_fact_jobs={len(df)} bridge_job_skill={len(skills)} outputs={list(queries)}")

if __name__ == "__main__":
    main()
