"""Cohort evaluation + Power BI exports. Run: python evaluate.py"""
import pandas as pd, sklearn.metrics.pairwise as pw
import engine as E
def run():
    d = E.data(); out = []
    for r in d.cands.itertuples():
        jt = d.jobs[d.jobs.title == r.Preferred_Role]
        if jt.empty:  # nearest job title when the role is not in the dataset
            i = pw.cosine_similarity(d.vec.transform([E.norm(r.Preferred_Role)]), d.vec.transform([E.norm(t) for t in d.jobs.title])).argmax(); jt = d.jobs.iloc[[i]]
        base = E.split(r.Previous_Skills); acts = [x[0] for x in E._activity_skills(r.Gap_Activities)]
        best = lambda s: max((E.score_job(s, j)["score"], j.job_id) for j in jt.itertuples())
        (a, _), (b, jid) = best(base), best(base + acts)
        out.append({"candidate_id": r.Candidate_ID, "career_gap_years": r.Career_Gap_Years, "preferred_role": r.Preferred_Role, "matched_job": jid,
                    "previous_skills_only": a, "with_break_activities": b, "uplift": round(b - a, 1), "meets_75": b >= E.THRESHOLD})
    return pd.DataFrame(out)
if __name__ == "__main__":
    import os; os.makedirs("exports", exist_ok=True); df = run(); df.to_csv("exports/cohort_evaluation.csv", index=False)
    d = E.data(); d.jobs.to_csv("exports/jobs.csv", index=False); d.projects.to_csv("exports/projects.csv", index=False)
    print(df[["previous_skills_only", "with_break_activities", "uplift"]].mean().round(1)); print("Exports written to ./exports")
