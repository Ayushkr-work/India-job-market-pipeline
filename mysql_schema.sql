-- MySQL version of the SQLite star schema built by etl.py
CREATE DATABASE IF NOT EXISTS job_market; USE job_market;
CREATE TABLE dim_company (company VARCHAR(150) PRIMARY KEY);
CREATE TABLE dim_city (city VARCHAR(80) PRIMARY KEY);
CREATE TABLE dim_skill (skill VARCHAR(80) PRIMARY KEY);
CREATE TABLE fact_jobs (
  job_id INT PRIMARY KEY, title VARCHAR(150), company VARCHAR(150), city VARCHAR(80),
  experience_min INT, experience_max INT, salary_min_lpa DECIMAL(5,2), salary_max_lpa DECIMAL(5,2),
  salary_mid_lpa DECIMAL(5,2), posted_date DATE, source_platform VARCHAR(50), is_fresher_friendly TINYINT,
  FOREIGN KEY (company) REFERENCES dim_company(company),
  FOREIGN KEY (city) REFERENCES dim_city(city));
CREATE TABLE bridge_job_skill (
  job_id INT, skill VARCHAR(80), PRIMARY KEY (job_id, skill),
  FOREIGN KEY (job_id) REFERENCES fact_jobs(job_id),
  FOREIGN KEY (skill) REFERENCES dim_skill(skill));
