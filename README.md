# ReEntry AI: Skills Over Gaps (Streamlit MVP)
Upload CV → enter career-break activities → extract skills → verify → match a job → compatibility score → projects if below 75%.

```
pip install -r requirements.txt
# AI: paste your Gemini key in the app's Settings page, or set GEMINI_API_KEY, or copy .streamlit/secrets.toml.example to secrets.toml
streamlit run app.py
python evaluate.py            # writes exports/*.csv for Power BI
```
Stack: Python, Streamlit, SQLite (schema.sql), Pandas, scikit-learn (TF-IDF skill similarity), PyMuPDF, Gemini (optional).
Rules: only verified skills count; related skills earn 50% partial credit; career-break length is never scored; certifications and qualifications are shown separately from the skill score; project skills are tagged "Project (portfolio)".
Power BI: Get Data → Text/CSV → exports/*.csv (cohort_evaluation, jobs, projects). Suggested visuals: avg score before/after, share meeting 75%, score by gap years, top missing skills.
Data: files in data/ are the supplied datasets (job dataset skill names are only partly aligned with the 150-skill master, so matching uses fuzzy similarity).
