<div align="center">

# 🌿 ReEntry AI

### *Your Skills Never Took a Break.*

An AI-assisted career re-entry platform that recognises the skills women build during career breaks, matches them to real job requirements, and turns skill gaps into practical portfolio projects.

`Python` · `Streamlit` · `SQLite` · `Pandas` · `scikit-learn` · `Gemini API` · `Power BI`

</div>

---

## Why this exists

Women leave work for childcare, caregiving, marriage or family reasons, then meet recruitment systems that reward unbroken CVs. Yet during those years they run household budgets, keep a self-help group's accounts, build home businesses, teach, and organise communities. Those are real skills that conventional CVs never show.

**ReEntry AI's answer is three steps: Recognise → Match → Rebuild.**

| | What happens | Why it matters |
|---|---|---|
| 🔍 **Recognise** | Skills are pulled from the CV *and* from career-break activities | The break becomes evidence, not a blank |
| 🎯 **Match** | A transparent weighted score against 100 job profiles | No black box, and the break length is never scored |
| 🛠️ **Rebuild** | Below 75%? Get 2–3 beginner projects aimed at the exact gaps | A path forward instead of a rejection |

---

## The journey

```mermaid
flowchart TD
    A[Home] --> B[Create profile]
    B --> C[Upload CV and enter break activities]
    C --> D[Skill discovery]
    D --> E[Review and confirm skills]
    E --> F[Opportunity matching]
    F -->|75% or more| G[Job recommendations]
    F -->|below 75%| H[Skill gap analysis]
    H --> I[Project recommendations]
    I --> J[Complete project]
    J --> K[Upload evidence]
    K --> L[Reassess compatibility]
    L --> F
```

---

## Features

- **Four-step onboarding** covering education, previous work, the career break and preferences, with CV upload (PDF, DOCX or TXT).
- **Skill discovery with evidence.** Every suggested skill shows where it came from. You confirm, mark "refresh needed", edit or remove it. Nothing counts until you say so.
- **Explainable job matching** across 100 sample jobs. Each card shows matched skills, skills to develop, and mandatory qualifications or certifications *separately* from the score.
- **Project recommendations** drawn from a 50-project dataset, picked to cover the heaviest gaps. Gemini can generate a project when the dataset has none.
- **Evidence and reassessment.** Upload a file or portfolio link, and your score is recalculated. Project skills are tagged **Project (portfolio)** and kept distinct from employment experience.
- **Personal dashboard** with metrics, category-wise skills, top matches, current gaps and completed projects.
- **Cohort evaluation** of 30 returnship candidates, with CSV exports ready for Power BI.

---

## How the AI is used

Gemini interprets messy text. Plain Python does everything that needs to be explainable.

| Task | Engine |
|---|---|
| Extract skills from CV and break activities | **Gemini** (rule-based fallback without a key) |
| Map break activities to skills | Activity catalogue + TF-IDF similarity |
| Decide whether two skills are related | TF-IDF character n-gram similarity (scikit-learn) |
| Score jobs, rank them, apply the 75% rule | Deterministic weighted formula |
| Choose projects from the dataset | Gap-coverage ranking |
| Generate a project when none fits, and write project instructions | **Gemini** |

### The scoring formula

```
Match score = Σ (skill weight × credit) ÷ Σ (all skill weights) × 100
```

- **Credit** is `1.0` for a matched skill, `0.5` for a related or "refresh needed" skill, and `0` for a missing one.
- **Weights** come from the job dataset, where each job's required skills carry weights that sum to 100.
- **75% or more** means a strong skills match. It is not a guarantee of eligibility, so certifications and qualifications are shown separately.
- **Career-break length is stored as a neutral note and is never an input to the score.**

---

## Quick start

```bash
# 1. create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 2. install dependencies
pip install -r requirements.txt

# 3. run the app
streamlit run app.py
```

Then open <http://localhost:8501>.

### Turning on AI

Pick **one** of these:

1. **In the app:** open **Settings**, paste your Gemini API key and press **Test connection**. This lasts for the session.
2. **Permanently (recommended):** rename `.streamlit/secrets.toml.example` to `secrets.toml` and set
   ```toml
   GEMINI_API_KEY = "your-key-here"
   ```
3. **Environment variable:** `setx GEMINI_API_KEY "your-key-here"` on Windows, or `export GEMINI_API_KEY=...` elsewhere.

The default model is `gemini-2.5-flash`. If Google renames or retires it, change the **Model** field in Settings.

> 🔒 Never commit `secrets.toml`. Add `.streamlit/secrets.toml` to your `.gitignore`.

Without a key the app still works, using rule-based extraction and the activity catalogue.

---

## Project structure

```
reentry-streamlit/
├── app.py            # Streamlit interface: all seven screens
├── engine.py         # extraction, matching, project recommendation, Gemini calls
├── db.py             # SQLite connection and dataset seeding
├── schema.sql        # database tables
├── evaluate.py       # cohort evaluation + Power BI exports
├── requirements.txt
├── data/             # the five supplied Excel datasets
└── .streamlit/       # theme and secrets template
```

**Database tables:** `Users`, `Career_History`, `Career_Break`, `Skills`, `User_Skills`, `Jobs`, `Match_Results`, `Projects`, `User_Projects`.

**Datasets (in `data/`):** Skills Master (150 skills), Job Dataset (100 jobs), Skill-Based Projects (50), Activity-Skill Mapping (40 activities), Women Returnship Candidates (30).

---

## Evaluation

Run `python evaluate.py` to score the 30 sample candidates against their preferred roles and write CSVs to `exports/`.

| Measure | Result |
|---|---|
| Average score, previous skills only | **25.5%** |
| Average score, plus career-break activity skills | **31.3%** (+5.8 points) |
| Candidates reaching 75% | **1 of 30** (before and after) |

These numbers are modest, and they should be read honestly. Most jobs in the dataset list specific tools (for example "Tally Prime" or "GST Filing") that are absent from the 150-skill master, so many matches depend on fuzzy similarity. Aligning the two vocabularies is the single biggest lever for better scores.

### Power BI

Get Data → Text/CSV → load `exports/cohort_evaluation.csv`, `jobs.csv` and `projects.csv`. Suggested visuals: average score before vs after, share of candidates meeting 75%, score by career-gap years, and the most common missing skills.

---

## Design principles

1. **Skills over gaps.** The length of a break never lowers a score.
2. **The user decides.** AI proposes skills; only confirmed ones count.
3. **Evidence over claims.** Every skill shows where it came from.
4. **No false promises.** Matches are compatibility, not eligibility. Mandatory certifications are flagged separately.
5. **Portfolio ≠ employment.** Project skills are labelled as such.

---

## Limitations

- Jobs, projects and candidates are **sample data**, not live listings.
- Skill-name alignment between datasets is imperfect (see Evaluation).
- Project entries have a title, skills, duration, difficulty and expected output, but no hand-written instructions. Gemini writes them when a key is set.
- There are no user accounts. Data is stored in a local `reentry.db` file.
- The matching can inherit bias from the job descriptions it uses. Ignoring break length does not by itself remove hiring bias.
- With Gemini on, CV and activity text is sent to Google's API. Don't upload real personal documents unless you're comfortable with that.

---

## Roadmap

- [ ] Align job skill vocabulary with the master skills list
- [ ] Verified live job listings
- [ ] Gap-friendly resume builder
- [ ] AI mock interviews
- [ ] Downloadable skills portfolio for employers
- [ ] Multilingual interface
- [ ] User accounts and cloud database

---

<div align="center">

**Your experience matters. Every skill counts.**

*ReEntry AI: Skills Over Gaps*

</div>
