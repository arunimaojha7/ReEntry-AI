"""ReEntry AI core: data loading, skill extraction, weighted matching, project recommendation.
LLM (Gemini) interprets text; deterministic Python does scoring so results are explainable."""
import os, re, json, functools
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).parent / "data"
THRESHOLD = 75
PARTIAL = 0.5  # credit for related-but-not-equivalent skills ("needs refresh")

def norm(s): return re.sub(r"[^a-z0-9+#/& ]", " ", str(s).lower()).strip()
def split(s): return [x.strip() for x in str(s).split(";") if x.strip() and str(s) != "nan"]

class Data:
    def __init__(self):
        self.skills = pd.read_excel(DATA / "Skills_Master_150-v2.xlsx", sheet_name="Skills_Master_150")
        self.jobs = pd.read_excel(DATA / "Job_Dataset_100_Rows.xlsx")
        self.projects = pd.read_excel(DATA / "Skill_Based_Projects_Dataset_50.xlsx", sheet_name="Practice_Projects_50")
        self.acts = pd.read_excel(DATA / "Activity_Skill_Mapping_Dataset.xlsx", sheet_name="Activities_Catalog").dropna(subset=["Activity_Description", "Potential_Skills"]).reset_index(drop=True)
        self.cands = pd.read_excel(DATA / "Women_Returnship_Candidates_30.xlsx", sheet_name="Candidates_30")
        self.jobs.columns = ["job_id", "title", "sector", "description", "required", "preferred", "weights", "qualification", "certs", "experience", "work_mode", "source"]
        # vocabulary for fuzzy skill similarity
        vocab = set(self.skills.Skill_Name)
        for c in ("required", "preferred"):
            for v in self.jobs[c].dropna(): vocab |= set(split(v))
        for v in self.projects.Target_Skills: vocab |= set(split(v))
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit([norm(v) for v in vocab])
        self.act_vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit(self.acts.Activity_Name + " " + self.acts.Activity_Description)
        # alias phrases from Alternative_Descriptions -> standard skill name
        self.alias = {}
        for _, r in self.skills.iterrows():
            for ph in str(r.get("Alternative_Descriptions", "")).split(","):
                if ph.strip() and ph.strip() != "nan": self.alias[norm(ph)] = r.Skill_Name

_D = None
def data():
    global _D
    _D = _D or Data()
    return _D

@functools.lru_cache(maxsize=None)
def sim(a, b):
    """Skill-to-skill match level: 1 equal, PARTIAL related, 0 none."""
    d = data(); na, nb = norm(a), norm(b)
    if na == nb: return 1.0
    ta, tb = set(na.split()), set(nb.split())
    if ta <= tb or tb <= ta: return PARTIAL
    m = d.vec.transform([na, nb])
    return PARTIAL if cosine_similarity(m[0], m[1])[0, 0] >= 0.5 else 0.0

# ---------- extraction ----------
def read_cv(file) -> str:
    name = file.name.lower()
    if name.endswith(".pdf"):
        import fitz
        return "\n".join(p.get_text() for p in fitz.open(stream=file.read(), filetype="pdf"))
    if name.endswith(".docx"):
        import docx
        return "\n".join(p.text for p in docx.Document(file).paragraphs)
    return file.read().decode("utf-8", "ignore")

def _rule_based(text, source):
    d, out = data(), []
    low = norm(text)
    for n in d.skills.Skill_Name:
        if re.search(r"\b" + re.escape(norm(n)) + r"\b", low):
            out.append((n, source, f"Mentioned in {source}"))
    for ph, n in d.alias.items():
        if len(ph) > 4 and re.search(r"\b" + re.escape(ph) + r"\b", low):
            out.append((n, source, f"'{ph}' found in {source}"))
    return out

def _activity_skills(text):
    """Map free-text break activities to catalog activities, then to their potential skills."""
    d, out = data(), []
    ca = d.act_vec.transform(d.acts.Activity_Name + " " + d.acts.Activity_Description)
    for line in [l.strip() for l in re.split(r"[\n;,]+", text) if l.strip()]:
        s = cosine_similarity(d.act_vec.transform([line]), ca)[0]
        i = int(s.argmax())
        if s[i] >= 0.2:
            for sk in split(d.acts.Potential_Skills[i]):
                out.append((sk, "Career-break activity", f"“{line}” ~ {d.acts.Activity_Name[i]}"))
    return out

DEFAULT_MODEL = "gemini-2.5-flash"  # editable in Settings; change if Google retires it

def _ai_json(prompt, key, model):
    from google import genai
    r = genai.Client(api_key=key).models.generate_content(model=model or DEFAULT_MODEL, contents=prompt, config={"response_mime_type": "application/json"})
    return json.loads(r.text)

def test_gemini(key, model=None):
    try:
        _ai_json('Return JSON {"ok": true}', key, model); return True, "Connected. AI features are active."
    except Exception as e:
        return False, f"{type(e).__name__}: {str(e)[:200]}"

def _gemini(cv, acts, key, model):
    names = ", ".join(data().skills.Skill_Name)
    prompt = ("Extract skills from this CV and these career-break activities. Prefer names from this standard list: " + names +
              '\nReturn ONLY a JSON list: [{"skill":str,"source":"CV"|"Career-break activity","evidence":str}]. '
              "Evidence must quote or closely paraphrase the text. Only include skills clearly supported. "
              "Never claim professional proficiency from informal activity.\n" + f"CV:\n{cv}\n\nACTIVITIES:\n{acts}")
    return [(x["skill"], x.get("source", "CV"), x.get("evidence", "")) for x in _ai_json(prompt, key, model)]

def extract_skills(cv_text="", activities="", previous_skills=(), key=None, model=None):
    """Returns (candidate skills, info message). Skills are unverified until the user confirms them."""
    key = key or os.getenv("GEMINI_API_KEY"); model = model or os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    found = [(s, "Previous work", "Listed by you") for s in previous_skills]
    info, ai = "Rule-based extraction. Add a Gemini API key in Settings for AI extraction.", []
    if key:
        try: ai = _gemini(cv_text, activities, key, model); info = f"AI extraction with Gemini ({model})."
        except Exception as e: info = f"Gemini call failed ({type(e).__name__}: {str(e)[:150]}). Used rule-based extraction instead."
    found += ai or (_rule_based(cv_text, "CV") + _rule_based(activities, "Career-break activity"))
    found += _activity_skills(activities)
    best = {}
    for s, src, ev in found:
        best.setdefault(norm(s), {"skill": s, "source": src, "evidence": ev, "status": "Needs confirmation"})
    return list(best.values()), info

def ai_project(job_title, gaps, key, model=None):
    """AI-generated portfolio project for gaps the dataset cannot cover. Returns a project dict or None."""
    if not key: return None
    try:
        p = _ai_json(f"Design one beginner-friendly portfolio project for someone returning to work as {job_title} who needs: {', '.join(gaps)}. "
                     'Return ONLY JSON {"title":str,"skills":[str],"duration":str,"difficulty":"Beginner","output":str}.', key, model)
        return {"id": "AI-" + norm(p["title"])[:20].replace(" ", "-"), "title": p["title"], "skills": p["skills"], "duration": p["duration"],
                "difficulty": p.get("difficulty", "Beginner"), "output": p["output"], "domain": "AI-generated", "why": "AI-generated to close your gap in: " + ", ".join(gaps)}
    except Exception:
        return None

def project_steps(p, job_title, key=None, model=None):
    """Step-by-step instructions: Gemini when available, otherwise a generic checklist."""
    if key:
        try: return _ai_json(f"Give 5 to 7 short step-by-step instructions (list of strings, JSON only) for this beginner project: {p['title']}. Skills: {', '.join(p['skills'])}. Expected output: {p['output']}. Include where to find free sample data.", key, model)
        except Exception: pass
    return ["Read the expected output and sketch the structure on paper.", "Find or create a small sample dataset (20 to 50 rows).", f"Build the core of the project using {', '.join(p['skills'][:3])}.",
            "Test it with sample entries and fix any errors.", "Add a short README or notes page explaining what you built.", f"Produce the final output: {p['output']}"]

# ---------- matching ----------
def score_job(user_skills, job):
    """Weighted match: sum(weight x credit) / sum(weights). Career-break length is NOT an input."""
    req, w = split(job.required), [float(x) for x in str(job.weights).split(";")]
    w = w if len(w) == len(req) else [100 / len(req)] * len(req)
    rows, got = [], 0.0
    for skill, wt in zip(req, w):
        best, via = 0.0, ""
        for u, mult in (user_skills.items() if isinstance(user_skills, dict) else [(u, 1.0) for u in user_skills]):
            lv = sim(u, skill) * mult
            if lv > best: best, via = lv, u
        status = "Matched" if best >= 1.0 else "Needs refresh" if best > 0 else "Missing"
        got += wt * best
        rows.append({"Skill": skill, "Weight": wt, "Status": status, "Based on": via})
    score = round(100 * got / sum(w), 1)
    certs = [] if pd.isna(job.certs) else split(str(job.certs).replace(" or ", ";"))
    return {"score": score, "rows": rows, "certs": str(job.certs) if certs else "",
            "decision": "Strong match" if score >= THRESHOLD else "Skill development"}

def rank_jobs(user_skills, n=5):
    d = data()
    res = [(score_job(user_skills, j)["score"], j.job_id, j.title, j.sector, j.work_mode) for j in d.jobs.itertuples()]
    return sorted(res, reverse=True)[:n]

# ---------- projects ----------
def recommend_projects(rows, job, n=3, exclude=()):
    """Pick up to n projects covering the heaviest missing / refresh skills."""
    d = data()
    gaps = [(r["Skill"], r["Weight"] * (1 if r["Status"] == "Missing" else .5)) for r in rows if r["Status"] != "Matched"]
    if not gaps: return []
    ctx = d.vec.transform([norm(job.title + " " + job.required)])
    picks, covered = [], set()
    for _ in range(n):
        best = None
        for p in d.projects.itertuples():
            if p.Project_ID in exclude or p.Project_ID in [x["id"] for x in picks]: continue
            tgt = split(p.Target_Skills); hit = []
            for g, w in gaps:
                if g in covered: continue
                lv = max((sim(g, t) for t in tgt), default=0)
                if lv > 0: hit.append((g, w * lv))
            txt = cosine_similarity(ctx, d.vec.transform([norm(p.Project_Title + " " + p.Target_Skills)]))[0, 0]
            val = sum(h[1] for h in hit) + 5 * txt
            if hit and (best is None or val > best[0]): best = (val, p, [h[0] for h in hit])
        if not best: break
        _, p, cov = best; covered |= set(cov)
        picks.append({"id": p.Project_ID, "title": p.Project_Title, "skills": split(p.Target_Skills), "duration": p.Estimated_Duration,
                      "difficulty": p.Difficulty, "output": p.Expected_Output, "domain": p.Primary_Domain,
                      "why": "Closes your gap in: " + ", ".join(cov)})
    return picks
