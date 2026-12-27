-- 1) JOIN + GROUP BY: most demanded skills
SELECT s.skill, COUNT(*) AS job_count
FROM bridge_job_skill b JOIN dim_skill s ON s.skill = b.skill
GROUP BY s.skill ORDER BY job_count DESC;
-- 2) GROUP BY + HAVING: average salary by city (only cities with 5+ jobs)
SELECT city, COUNT(*) AS jobs, ROUND(AVG(salary_mid_lpa),2) AS avg_salary_lpa
FROM fact_jobs GROUP BY city HAVING COUNT(*) >= 5 ORDER BY avg_salary_lpa DESC;
-- 3) CTE: fresher-friendly roles
WITH fresher AS (SELECT * FROM fact_jobs WHERE is_fresher_friendly = 1)
SELECT title, COUNT(*) AS fresher_jobs FROM fresher GROUP BY title ORDER BY fresher_jobs DESC;
-- 4) Window ROW_NUMBER: highest-paying job per city
WITH ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY salary_mid_lpa DESC) AS rn FROM fact_jobs)
SELECT city, title, company, salary_mid_lpa FROM ranked WHERE rn = 1 ORDER BY salary_mid_lpa DESC;
-- 5) Window LAG: month-over-month posting change (SQLite strftime, MySQL: DATE_FORMAT(posted_date,'%Y-%m'))
WITH monthly AS (SELECT strftime('%Y-%m', posted_date) AS month, COUNT(*) AS jobs FROM fact_jobs GROUP BY month)
SELECT month, jobs, LAG(jobs) OVER (ORDER BY month) AS prev_month,
       jobs - LAG(jobs) OVER (ORDER BY month) AS change_vs_prev FROM monthly ORDER BY month;
