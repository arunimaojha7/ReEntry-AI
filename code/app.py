import html, os
import pandas as pd, streamlit as st
import engine as E, db

st.set_page_config(page_title="ReEntry AI: Skills Over Gaps", page_icon="🌿", layout="wide")
D = E.data(); con = db.seed(D)
S = st.session_state
for k, v in dict(page="home", step=1, p={}, cands=[], uid=None, sel=None, proj=None, before={}, done=[], extract_info="", api_key="", model=E.DEFAULT_MODEL, reassess=None).items():
    S.setdefault(k, v)
try: S.setdefault("secret_key", st.secrets.get("GEMINI_API_KEY", ""))
except Exception: S.setdefault("secret_key", "")
KEY = S.api_key or S.secret_key or os.getenv("GEMINI_API_KEY", "")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@500;600;700&display=swap');
html,body,[class*="css"]{font-family:Inter,sans-serif;color:#29252D}
h1,h2,h3,h4{font-family:Poppins,sans-serif!important;color:#4B285E!important}
.block-container{max-width:1100px;padding-top:4.5rem}
.stButton>button{border-radius:12px;font-weight:600;padding:.55rem 1.1rem;border:1px solid #4B285E}
.stButton>button[kind="primary"]{background:#4B285E;color:#fff}
.card{background:#fff;border-radius:16px;padding:18px 20px;box-shadow:0 2px 10px rgba(75,40,94,.10);margin-bottom:14px}
.hero{background:linear-gradient(135deg,#E9DDF2,#FAF8F4);border-radius:22px;padding:34px}
.chip{display:inline-block;background:#E9DDF2;color:#4B285E;border-radius:99px;padding:3px 11px;font-size:13px;margin:2px 4px 2px 0}
.chip.g{background:#DCE8DF;color:#1f4a35}.chip.c{background:#f6dcd7;color:#8a3b2e}
.badge{font-size:12px;font-weight:600;border-radius:99px;padding:3px 10px}
.b1{background:#DCE8DF;color:#1f4a35}.b2{background:#E9DDF2;color:#4B285E}.b3{background:#f6dcd7;color:#8a3b2e}
.big{font:700 34px Poppins,sans-serif;color:#4B285E}.mut{color:#6b6470;font-size:14px}
.step{display:inline-block;padding:4px 12px;border-radius:99px;font-size:13px;margin-right:6px;background:#E9DDF2;color:#4B285E}
.step.on{background:#4B285E;color:#fff}
.bar{height:10px;border-radius:6px;background:#E9DDF2;overflow:hidden}.bar i{display:block;height:100%;background:#D9897C}
.note{background:#DCE8DF;border-radius:12px;padding:10px 14px;font-size:14px}
</style>""", unsafe_allow_html=True)

esc = lambda x: html.escape(str(x))
def go(page): S.page = page; st.rerun()
def chips(items, cls=""): return "".join(f'<span class="chip {cls}">{esc(i)}</span>' for i in items) or '<span class="mut">None</span>'
def bar(p): return f'<div class="bar"><i style="width:{min(p,100)}%"></i></div>'
def stepper(i):
    names = ["Profile", "Skill discovery", "Matching", "Skill gaps & projects", "Submit evidence"]
    st.markdown("".join(f'<span class="step {"on" if n == i else ""}">{n+1}. {t}</span>' for n, t in enumerate(names)), unsafe_allow_html=True); st.write("")
def mults(): return {c["skill"]: (1.0 if c["status"] == "Confirmed" else .5) for c in S.cands if c["status"] != "Needs confirmation"}
def jobrow(jid): return next(D.jobs[D.jobs.job_id == jid].itertuples())
def badge(sc): return ("b1", "Strong potential match") if sc >= 75 else ("b2", "Additional skills recommended") if sc >= 50 else ("b3", "More technical skills needed")
def ai_state(): return "🟢 AI active (Gemini)" if KEY else "⚪ Rule-based mode"

# ---------- top navigation ----------
n = st.columns([2.2, 1, 1.3, 1, 1.1, 1, 1.3])
n[0].markdown("### 🌿 ReEntry AI")
for col, (lbl, pg) in zip(n[1:6], [("Home", "home"), ("How it works", "home"), ("About", "about"), ("Dashboard", "dash"), ("Settings", "settings")]):
    if col.button(lbl, key="nav" + lbl, width="stretch"): go(pg)
if n[6].button("Get started", type="primary", width="stretch", key="navgs"): S.step = 1; go("profile")
st.caption(ai_state())

# ---------- SCREEN 1: landing ----------
if S.page == "home":
    a, b = st.columns([3, 2])
    with a:
        st.markdown('<div class="hero"><h1>Your Career. Your Skills. Your Comeback.</h1><p>A career break doesn’t define your capabilities. Discover your transferable skills, find opportunities that match your abilities, and take confident steps towards your next career.</p></div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        if c1.button("Get started", type="primary", key="h1"): S.step = 1; go("profile")
        c2.button("Explore how it works", key="h2")
    b.markdown("""<svg viewBox="0 0 320 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="A woman with skills connecting to a job match">
    <rect width="320" height="300" rx="24" fill="#E9DDF2"/><circle cx="110" cy="95" r="30" fill="#4B285E"/><path d="M55 230q0-80 55-80t55 80z" fill="#4B285E"/>
    <rect x="170" y="40" width="120" height="30" rx="15" fill="#fff"/><text x="230" y="60" font-size="13" text-anchor="middle" fill="#4B285E">Budgeting</text>
    <rect x="185" y="90" width="110" height="30" rx="15" fill="#DCE8DF"/><text x="240" y="110" font-size="13" text-anchor="middle" fill="#1f4a35">Organisation</text>
    <rect x="170" y="140" width="125" height="30" rx="15" fill="#fff"/><text x="232" y="160" font-size="13" text-anchor="middle" fill="#4B285E">Excel</text>
    <rect x="40" y="245" width="240" height="40" rx="14" fill="#D9897C"/><text x="160" y="270" font-size="14" font-weight="600" text-anchor="middle" fill="#fff">Accounts Assistant · 80% match</text></svg>""", unsafe_allow_html=True)
    st.write("")
    f = st.columns(3)
    for col, (t, d) in zip(f, [("🔍 Discover Your Skills", "Identify professional and transferable skills from your previous experience and career-break activities."),
                               ("🎯 Find Your Match", "Discover employment opportunities based on your capabilities."),
                               ("🛠️ Build Your Future", "Bridge skill gaps through practical, beginner-friendly projects.")]):
        col.markdown(f'<div class="card"><h4>{t}</h4><p>{d}</p></div>', unsafe_allow_html=True)
    st.subheader("How it works")
    h = st.columns(3)
    for col, (i, t) in zip(h, [(1, "Tell us your story: upload your CV and describe your career-break activities."), (2, "Review and confirm the skills we find. You stay in control."), (3, "See your matches, then build projects that close any gaps.")]):
        col.markdown(f'<div class="card"><div class="big">{i}</div>{t}</div>', unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center'>Your experience matters. Every skill counts.</h3><p class='mut' style='text-align:center'>ReEntry AI — Your Skills Never Took a Break.</p>", unsafe_allow_html=True)

elif S.page == "about":
    st.header("About ReEntry AI")
    st.markdown('<div class="card">Women often leave work for childcare, caregiving or family reasons, then face recruitment systems that reward continuous employment. Meanwhile they build real skills: managing household finances, running home businesses, volunteering, teaching. ReEntry AI recognises those skills, matches them to job requirements with a transparent weighted score, and recommends practical projects to close gaps. <b>A career break should not erase a woman’s professional potential.</b></div>', unsafe_allow_html=True)
    st.markdown('<div class="note">Prototype: jobs, skills and projects come from sample datasets. Scores show weighted skill compatibility, not a guarantee of employment. Career-break length is never used in scoring.</div>', unsafe_allow_html=True)

# ---------- SCREEN 2: onboarding ----------
elif S.page == "profile":
    stepper(0); P = S.p
    st.header("Let’s build your profile")
    st.progress(S.step / 4, text=f"Step {S.step} of 4")
    t = lambda lbl, k, d="": P.__setitem__(k, st.text_input(lbl, P.get(k, d), key="w" + k))
    if S.step == 1:
        t("Full name", "name"); t("Highest educational qualification", "edu", "B.Com"); t("Field of study", "field"); t("Certifications (comma separated)", "certs"); t("Preferred location", "loc")
        P["mode"] = st.selectbox("Preferred work mode", ["Any", "Remote", "Hybrid", "Office"], index=["Any", "Remote", "Hybrid", "Office"].index(P.get("mode", "Any")))
    elif S.step == 2:
        t("Previous job title", "prev_role"); t("Previous industry", "industry"); P["yrs"] = st.number_input("Years of experience", 0.0, 40.0, float(P.get("yrs", 3)))
        P["resp"] = st.text_area("Previous responsibilities", P.get("resp", ""), placeholder="e.g. Prepared monthly reports in Excel, handled supplier invoices")
        cv = st.file_uploader("Upload your CV (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])
        if cv: P["cv_text"] = E.read_cv(cv); st.success("CV read. Text stays on this device unless you enable Gemini.")
    elif S.step == 3:
        P["gap"] = st.number_input("Duration of career break (years). Never used in scoring.", 0.0, 30.0, float(P.get("gap", 3)))
        t("Reason for break (optional)", "reason")
        P["acts"] = st.text_area("What have you been involved in during your career break?", P.get("acts", ""), height=150,
                                 placeholder="One activity per line, e.g.\nManaged household finances\nRan a small home-based business")
        st.caption("Ideas: Managed household finances · Ran a small home-based business · Coordinated community activities · Helped with family business operations · Volunteered with an organisation")
        P["learned"] = st.text_area("Skills you learned or responsibilities you managed (optional)", P.get("learned", ""))
    else:
        P["roles"] = st.multiselect("Preferred job roles", sorted(D.jobs.title.unique()), default=P.get("roles", []))
        P["inds"] = st.multiselect("Preferred industries", sorted(D.jobs.sector.unique()), default=P.get("inds", []))
        P["hours"] = st.radio("Hours", ["Full-time", "Part-time", "Either"], horizontal=True, index=["Full-time", "Part-time", "Either"].index(P.get("hours", "Either")))
        P["consent"] = st.checkbox("I consent to ReEntry AI processing this information" + (" (including sending text to Gemini)." if KEY else "."), P.get("consent", False))
    a, b, _ = st.columns([1, 1.6, 3])
    if S.step > 1 and a.button("Back"): S.step -= 1; st.rerun()
    if S.step < 4 and b.button("Next", type="primary"):
        if S.step == 1 and not P.get("name"): st.error("Please enter your name so we can personalise your plan.")
        else: S.step += 1; st.rerun()
    if S.step == 4 and b.button("Analyse my skills", type="primary", disabled=not P.get("consent")):
        with st.spinner("Discovering your skills…"):
            cur = con.execute("insert into Users(name,education,location,preferred_role,work_mode,certifications) values(?,?,?,?,?,?)", (P.get("name"), P.get("edu"), P.get("loc"), ", ".join(P.get("roles", [])), P.get("mode"), P.get("certs")))
            S.uid = cur.lastrowid; con.execute("insert into Career_History values(?,?,?)", (S.uid, P.get("prev_role"), P.get("yrs"))); con.execute("insert into Career_Break values(?,?,?)", (S.uid, P.get("gap"), P.get("acts"))); con.commit()
            S.cands, S.extract_info = E.extract_skills(P.get("cv_text", "") + "\n" + P.get("resp", ""), P.get("acts", "") + "\n" + P.get("learned", ""), key=KEY, model=S.model)
            S.certs = [c.strip().lower() for c in P.get("certs", "").split(",") if c.strip()]
        go("skills")

# ---------- SCREEN 3: skill discovery ----------
elif S.page == "skills":
    stepper(1)
    if not S.cands: st.info("No skills yet. Complete your profile first."); st.button("Create profile", on_click=lambda: S.update(page="profile"))
    else:
        st.header("Discover the Skills You’ve Built.")
        st.write("Your experiences may have developed more skills than you realise.")
        st.markdown(f'<div class="note">These are potential skills identified from your experiences. Review and confirm them before proceeding. <br><span class="mut">{esc(S.extract_info)}</span></div>', unsafe_allow_html=True); st.write("")
        def card(i, c):
            col = "g" if c["status"] == "Confirmed" else "c" if c["status"] == "Refresh needed" else ""
            st.markdown(f'<div class="card"><b>{esc(c["skill"])}</b> <span class="chip {col}">{c["status"]}</span><br><span class="mut">{esc(c["evidence"])}</span></div>', unsafe_allow_html=True)
            x = st.columns([1, 1, 1, 1, 3])
            if x[0].button("Confirm", key=f"c{i}"): c["status"] = "Confirmed"; st.rerun()
            if x[1].button("Refresh", key=f"r{i}", help="I have this skill but need to refresh it"): c["status"] = "Refresh needed"; st.rerun()
            nm = x[3].text_input("Edit", c["skill"], key=f"e{i}", label_visibility="collapsed")
            if nm != c["skill"]: c["skill"] = nm
            if x[2].button("Remove", key=f"d{i}"): S.cands.pop(i); st.rerun()
        A = [(i, c) for i, c in enumerate(S.cands) if c["source"] in ("CV", "Previous work")]
        B = [(i, c) for i, c in enumerate(S.cands) if (i, c) not in A]
        st.subheader("A. Skills from previous employment")
        for i, c in A: card(i, c)
        if not A: st.caption("None found. Add your CV or responsibilities in your profile.")
        st.subheader("B. Potential skills from career-break activities")
        for i, c in B: card(i, c)
        add = st.text_input("Add a skill we missed")
        if st.button("Add skill") and add: S.cands.append({"skill": add, "source": "Added by me", "evidence": "Manual entry", "status": "Confirmed"}); st.rerun()
        ok = sum(c["status"] != "Needs confirmation" for c in S.cands)
        if st.button(f"Confirm my skills & find opportunities ({ok} reviewed)", type="primary", disabled=ok == 0):
            con.execute("delete from User_Skills where user_id=?", (S.uid,))
            con.executemany("insert or replace into User_Skills values(?,?,?,?,?)", [(S.uid, c["skill"], c["source"], c["evidence"], int(c["status"] == "Confirmed")) for c in S.cands]); con.commit(); go("match")

# ---------- SCREEN 4: matching ----------
elif S.page == "match":
    stepper(2)
    if not mults(): st.info("Confirm at least one skill first."); st.stop()
    st.header("Opportunities That Match Your Skills.")
    st.write("Explore roles based on your capabilities, experience and preferences.")
    mode = S.p.get("mode", "Any")
    jobs = D.jobs if mode == "Any" else D.jobs[D.jobs.work_mode.str.lower().str.startswith(mode.lower()[:3])]
    res = []
    for j in jobs.itertuples():
        r = E.score_job(mults(), j); res.append((r["score"], j, r))
    pin = set(S.p.get("roles", [])); res.sort(key=lambda x: (x[1].title not in pin, -x[0]))
    show = res[:6]
    m = st.columns(3)
    for col, (v, l) in zip(m, [(sum(c["status"] != "Needs confirmation" for c in S.cands), "Skills confirmed"), (len(jobs), "Jobs analysed"), (sum(x[0] >= 75 for x in res), "Strong matches (75%+)")]):
        col.markdown(f'<div class="card"><div class="big">{v}</div>{l}</div>', unsafe_allow_html=True)
    st.markdown('<div class="note">Job profiles are <b>sample opportunities</b>. The score is weighted skill compatibility, not a guarantee of employment. Required certifications and qualifications are shown separately. Career-break duration is not a factor.</div>', unsafe_allow_html=True); st.write("")
    for sc, j, r in show:
        cl, lb = badge(sc)
        got = [x["Skill"] for x in r["rows"] if x["Status"] == "Matched"]; dev = [x["Skill"] for x in r["rows"] if x["Status"] != "Matched"]
        st.markdown(f'<div class="card"><div style="display:flex;justify-content:space-between"><h4 style="margin:0">{esc(j.title)}</h4><div class="big">{sc:.0f}%</div></div>'
                    f'<span class="mut">{esc(j.sector)} · {esc(j.work_mode)}</span> <span class="badge {cl}">{lb}</span>{bar(sc)}<p style="margin:8px 0 2px"><b>Skills matched</b></p>{chips(got, "g")}'
                    f'<p style="margin:8px 0 2px"><b>Skills to develop</b></p>{chips(dev, "c")}<p class="mut" style="margin-top:8px">Requires: {esc(j.qualification)}{" · Certification: " + esc(j.certs) if r["certs"] else ""}</p></div>', unsafe_allow_html=True)
        if st.button("View match details", key="v" + j.job_id): S.sel = j.job_id; S.before = {j.job_id: sc}; go("gap")

# ---------- SCREEN 5: gaps & projects ----------
elif S.page == "gap":
    stepper(3)
    if not S.sel: st.info("Choose a job from your matches first."); st.stop()
    job = jobrow(S.sel); r = E.score_job(mults(), job)
    st.header("Your Next Step Starts Here.")
    st.write("Not every skill needs to be present today. You can build and demonstrate new capabilities.")
    cl, lb = badge(r["score"])
    st.markdown(f'<div class="card"><h4 style="margin:0">{esc(job.title)} — current compatibility: {r["score"]:.0f}%</h4>{bar(r["score"])}<p class="mut">Qualification: {esc(job.qualification)} · Experience: {esc(job.experience)}</p></div>', unsafe_allow_html=True)
    gaps = [x for x in r["rows"] if x["Status"] != "Matched"]
    st.dataframe(pd.DataFrame(r["rows"]), hide_index=True, width="stretch")
    if r["certs"] and not any(h in r["certs"].lower() for h in S.get("certs", [])): st.error(f"Required certification not yet held: {r['certs']}. This is checked separately from your skill score.")
    if r["score"] >= E.THRESHOLD: st.success("Strong skills match. You can proceed with an application. Projects below are optional ways to strengthen your portfolio.")
    done = [x[0] for x in con.execute("select project_id from User_Projects where user_id=? and status='completed'", (S.uid,))]
    projs = E.recommend_projects(r["rows"], job, exclude=done)
    covered = " ".join(" ".join(p["skills"]) for p in projs)
    uncovered = [g["Skill"] for g in gaps if not any(E.sim(g["Skill"], s) for p in projs for s in p["skills"])]
    if uncovered and len(projs) < 3:
        ap = E.ai_project(job.title, uncovered[:3], KEY, S.model)
        if ap: projs.append(ap)
    st.subheader("Recommended projects")
    st.caption("Portfolio projects demonstrate skills. They are not employment experience.")
    for p in projs:
        st.markdown(f'<div class="card"><h4 style="margin:0">{esc(p["title"])}</h4><span class="chip">{esc(p["difficulty"])}</span><span class="chip">{esc(p["duration"])}</span>{"<span class=chip>AI-generated</span>" if p["domain"] == "AI-generated" else ""}<br>{chips(p["skills"])}<p style="margin:8px 0 2px"><b>Why:</b> {esc(p["why"])}</p><p style="margin:0"><b>Expected output:</b> {esc(p["output"])}</p></div>', unsafe_allow_html=True)
        if st.button("Start project", key="s" + p["id"], type="primary"): S.proj = p; S.steps = E.project_steps(p, job.title, KEY, S.model); go("submit")
    if not projs and gaps: st.info("No matching projects in the dataset for these gaps. Add a Gemini key in Settings to generate one.")

# ---------- SCREEN 6: submission & reassessment ----------
elif S.page == "submit":
    stepper(4)
    p = S.proj
    if not p: st.info("Start a project from the previous step."); st.stop()
    st.header("Show What You’ve Built.")
    st.markdown(f'<div class="card"><h4 style="margin:0">{esc(p["title"])}</h4>{chips(p["skills"])}<p class="mut">Expected output: {esc(p["output"])}</p></div>', unsafe_allow_html=True)
    if S.get("submitted") != p["id"]:
        st.subheader("Instructions and checklist")
        ticks = [st.checkbox(s, key=f"t{i}{p['id']}") for i, s in enumerate(S.get("steps", []))]
        up = st.file_uploader("Upload your completed project file", key="up" + p["id"]); link = st.text_input("Portfolio link (optional)")
        desc = st.text_area("Describe the work you completed", placeholder="What did you build, which tools did you use, what did you learn?")
        if st.button("Submit project evidence", type="primary", disabled=not (desc and (up or link))):
            ev = f"{desc} | file: {up.name if up else '-'} | link: {link or '-'}"
            con.execute("insert or replace into User_Projects values(?,?,?,?,datetime('now'))", (S.uid, p["id"], "completed", ev)); con.commit()
            have = {E.norm(c["skill"]) for c in S.cands}
            for sk in p["skills"]:
                if E.norm(sk) not in have: S.cands.append({"skill": sk, "source": "Project (portfolio)", "evidence": f"{p['title']}: {desc[:80]}", "status": "Confirmed"})
                else:
                    for c in S.cands:
                        if E.norm(c["skill"]) == E.norm(sk): c["status"] = "Confirmed"
            S.submitted = p["id"]; S.reassess = None; st.rerun()
    else:
        st.success("Your project evidence has been submitted.")
        if st.button("Reassess my compatibility", type="primary") or S.reassess:
            job = jobrow(S.sel); new = E.score_job(mults(), job); old = S.before.get(S.sel, 0); S.reassess = new["score"]
            a, b = st.columns(2); a.metric("Previous score", f"{old:.0f}%"); b.metric("Updated score", f"{new['score']:.0f}%", f"{new['score'] - old:+.0f} points")
            c1, c2 = st.columns(2)
            c1.markdown("**Previously confirmed skills**"); c1.markdown(chips([c["skill"] for c in S.cands if c["status"] == "Confirmed" and c["source"] != "Project (portfolio)"], "g"), unsafe_allow_html=True)
            c1.markdown("**Demonstrated through portfolio projects**"); c1.markdown(chips([c["skill"] for c in S.cands if c["source"] == "Project (portfolio)"]), unsafe_allow_html=True)
            c2.markdown("**Still requiring development**"); c2.markdown(chips([x["Skill"] for x in new["rows"] if x["Status"] != "Matched"], "c"), unsafe_allow_html=True)
            st.caption("Portfolio evidence shows practical ability. It is separate from previous employment experience.")
        a, b = st.columns(2)
        if a.button("Back to matches"): S.submitted = None; go("match")
        if b.button("Go to dashboard"): go("dash")

# ---------- SCREEN 7: dashboard ----------
elif S.page == "dash":
    with st.sidebar:
        st.markdown("### Menu"); sec = st.radio("Section", ["Overview", "My profile", "My skills", "Job matches", "Recommended projects", "Completed projects"], label_visibility="collapsed")
        if st.button("Settings", key="sbset"): go("settings")
    if not S.cands: st.info("Your dashboard fills in after you create a profile."); st.stop()
    name = S.p.get("name") or "there"
    st.header(f"Welcome back, {name}!")
    st.write("Your next opportunity starts with the skills you already have.")
    conf = [c for c in S.cands if c["status"] == "Confirmed"]
    res = sorted(((E.score_job(mults(), j)["score"], j.title, j.job_id) for j in D.jobs.itertuples()), reverse=True) if mults() else []
    comp = pd.read_sql("select p.project_title, u.evidence, u.status from User_Projects u join Projects p using(project_id) where user_id=?", con, params=(S.uid,))
    m = st.columns(4)
    for col, (v, l) in zip(m, [(len(S.cands), "Skills identified"), (len(conf), "Skills confirmed"), (sum(x[0] >= 75 for x in res), "Matching opportunities"), (len(comp), "Projects completed")]):
        col.markdown(f'<div class="card"><div class="big">{v}</div>{l}</div>', unsafe_allow_html=True)
    cat = dict(zip(D.skills.Skill_Name.str.lower(), D.skills.Skill_Category))
    if sec in ("Overview", "My skills", "My profile"):
        df = pd.DataFrame([{"Category": cat.get(c["skill"].lower(), "Other"), "Confirmed": c["status"] == "Confirmed"} for c in S.cands])
        st.subheader("Skills profile by category"); st.bar_chart(df.groupby("Category").agg(Identified=("Confirmed", "size"), Confirmed=("Confirmed", "sum")))
        st.dataframe(pd.DataFrame(S.cands), hide_index=True, width="stretch")
    if sec in ("Overview", "Job matches"):
        st.subheader("Recommended opportunities")
        for sc, t, jid in res[:5]: st.markdown(f'<div class="card"><b>{esc(t)}</b> <span class="mut">{sc:.0f}% compatibility</span>{bar(sc)}</div>', unsafe_allow_html=True)
        if res:
            gaps = pd.Series([x["Skill"] for sc, t, jid in res[:5] for x in E.score_job(mults(), jobrow(jid))["rows"] if x["Status"] != "Matched"]).value_counts().head(5)
            st.subheader("Current skill gaps"); st.markdown(chips(gaps.index.tolist(), "c"), unsafe_allow_html=True)
    if sec in ("Overview", "Completed projects", "Recommended projects"):
        st.subheader("Completed projects"); st.dataframe(comp, hide_index=True, width="stretch") if len(comp) else st.caption("None yet. Start a project from a job match.")
        if S.reassess is not None: st.subheader("Most recent reassessment"); st.metric("Compatibility", f"{S.reassess:.0f}%")

# ---------- settings ----------
elif S.page == "settings":
    st.header("Settings")
    st.subheader("Gemini AI")
    st.write("Paste your Gemini API key to turn on AI skill extraction and AI-generated project suggestions. Without it, the app uses rule-based extraction.")
    S.api_key = st.text_input("Gemini API key", S.api_key, type="password", help="Kept in this session only. To keep it between sessions, use .streamlit/secrets.toml or the GEMINI_API_KEY environment variable.")
    S.model = st.text_input("Model", S.model, help="Change this if Google renames or retires the model.")
    if st.button("Test connection", type="primary"):
        ok, msg = E.test_gemini(S.api_key or S.secret_key or os.getenv("GEMINI_API_KEY", ""), S.model); (st.success if ok else st.error)(msg)
    st.caption(ai_state() + ". Text from your CV and activities is sent to Google’s Gemini API when AI is active.")
    st.subheader("Privacy"); st.write("Your information is stored only in the local SQLite file reentry.db on the machine running this app.")
