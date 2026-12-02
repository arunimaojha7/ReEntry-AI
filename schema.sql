CREATE TABLE IF NOT EXISTS Users (user_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, education TEXT, location TEXT, preferred_role TEXT, work_mode TEXT, certifications TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS Career_History (user_id INTEGER, previous_role TEXT, years REAL);
CREATE TABLE IF NOT EXISTS Career_Break (user_id INTEGER, gap_years REAL, activities TEXT); -- neutral attribute, never used in scoring
CREATE TABLE IF NOT EXISTS Skills (skill_id TEXT PRIMARY KEY, skill_name TEXT, category TEXT);
CREATE TABLE IF NOT EXISTS User_Skills (user_id INTEGER, skill_name TEXT, source TEXT, evidence TEXT, verified INTEGER DEFAULT 0, PRIMARY KEY (user_id, skill_name));
CREATE TABLE IF NOT EXISTS Jobs (job_id TEXT PRIMARY KEY, job_title TEXT, sector TEXT, description TEXT, required TEXT, preferred TEXT, weights TEXT, qualification TEXT, certs TEXT, experience TEXT, work_mode TEXT);
CREATE TABLE IF NOT EXISTS Match_Results (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, job_id TEXT, score REAL, decision TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS Projects (project_id TEXT PRIMARY KEY, project_title TEXT, target_skills TEXT, estimated_duration TEXT, difficulty TEXT, expected_output TEXT);
CREATE TABLE IF NOT EXISTS User_Projects (user_id INTEGER, project_id TEXT, status TEXT, evidence TEXT, completed_at TEXT, PRIMARY KEY (user_id, project_id));
