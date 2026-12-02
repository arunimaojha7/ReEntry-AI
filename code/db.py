import sqlite3, pandas as pd
from pathlib import Path
DB = Path(__file__).parent / "reentry.db"
def conn():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.executescript(open(Path(__file__).parent / "schema.sql").read()); return c
def seed(d):
    c = conn()
    if c.execute("select count(*) from Jobs").fetchone()[0] == 0:
        d.skills[["Skill_ID", "Skill_Name", "Skill_Category"]].rename(columns={"Skill_ID": "skill_id", "Skill_Name": "skill_name", "Skill_Category": "category"}).to_sql("Skills", c, if_exists="append", index=False)
        d.jobs[["job_id", "title", "sector", "description", "required", "preferred", "weights", "qualification", "certs", "experience", "work_mode"]].rename(columns={"title": "job_title"}).to_sql("Jobs", c, if_exists="append", index=False)
        d.projects.rename(columns=str.lower).rename(columns={"project_id": "project_id"})[["project_id", "project_title", "target_skills", "estimated_duration", "difficulty", "expected_output"]].to_sql("Projects", c, if_exists="append", index=False)
        c.commit()
    return c
