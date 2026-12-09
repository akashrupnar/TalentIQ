from collections import Counter

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import database
from utils.job_matcher import recommendation
from utils.ui import candidate_selector, score_colour, skill_chips

st.title("📊 Dashboard")

candidates = database.get_candidates()
if not candidates:
    st.info("No resumes yet. Go to **Upload Resumes** first.")
    st.stop()

scored = [c for c in candidates if c["ats_score"] is not None]

# ---------------------------------------------------------------------------
# Overview of all candidates
# ---------------------------------------------------------------------------
st.subheader("Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Candidates", len(candidates))
c2.metric("Scored", len(scored))
c3.metric("Average ATS score", f"{sum(c['ats_score'] for c in scored) / len(scored):.1f}%" if scored else "–")
c4.metric("Shortlisted", sum(1 for c in scored if recommendation(c["ats_score"])[0] == "Shortlist"))

if scored:
    left, right = st.columns(2)

    with left:
        scores = pd.DataFrame({"ATS score (%)": [c["ats_score"] for c in scored]})
        histogram = px.histogram(scores, x="ATS score (%)", nbins=10, range_x=[0, 100],
                                 title="Score distribution")
        st.plotly_chart(histogram)

    with right:
        missing_counts = Counter(skill for c in scored for skill in c["missing_skills"])
        if missing_counts:
            top_missing = pd.DataFrame(missing_counts.most_common(10), columns=["Skill", "Candidates missing it"])
            bar = px.bar(top_missing, x="Candidates missing it", y="Skill", orientation="h",
                         title="Most common missing skills")
            bar.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(bar)
        else:
            st.success("No missing skills across candidates.")
else:
    st.info("Run **Job Matcher** to see score charts.")

all_skills = Counter(skill for c in candidates for skill in c["skills"])
if all_skills:
    skills_df = pd.DataFrame(all_skills.most_common(15), columns=["Skill", "Candidates"])
    skills_chart = px.bar(skills_df, x="Skill", y="Candidates", title="Most common skills in uploaded resumes")
    st.plotly_chart(skills_chart)

# ---------------------------------------------------------------------------
# One candidate
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Candidate view")
candidate = candidate_selector()

info_col, gauge_col = st.columns([1, 1])
with info_col:
    st.markdown(f"### {candidate['full_name']}")
    st.write(f"📧 {candidate['email'] or '–'}")
    st.write(f"📞 {candidate['phone'] or '–'}")
    st.write(f"🎓 {candidate['education'] or '–'}")
    st.write(f"💼 {candidate['experience']}")
    st.markdown(f"**Skills ({len(candidate['skills'])})**")
    skill_chips(candidate["skills"], "neutral")

with gauge_col:
    if candidate["ats_score"] is None:
        st.info("This resume has not been scored yet. Run **Job Matcher**.")
    else:
        score = candidate["ats_score"]
        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                number={"suffix": "%"},
                title={"text": f"ATS score · {recommendation(score)[0]}"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": score_colour(score)},
                    "steps": [
                        {"range": [0, 35], "color": "#fee2e2"},
                        {"range": [35, 60], "color": "#fef3c7"},
                        {"range": [60, 100], "color": "#dcfce7"},
                    ],
                },
            )
        )
        gauge.update_layout(height=280, margin={"t": 60, "b": 10})
        st.plotly_chart(gauge)

        pie = px.pie(
            values=[len(candidate["matched_skills"]), len(candidate["missing_skills"])],
            names=["Matched", "Missing"],
            hole=0.55,
            color=["Matched", "Missing"],
            color_discrete_map={"Matched": "#16a34a", "Missing": "#dc2626"},
            title="Job skills matched",
        )
        pie.update_layout(height=280, margin={"t": 50, "b": 10})
        st.plotly_chart(pie)

if candidate["ats_score"] is not None:
    left, right = st.columns(2)
    with left:
        st.markdown("**✅ Matched skills**")
        skill_chips(candidate["matched_skills"], "good")
    with right:
        st.markdown("**❌ Missing skills**")
        skill_chips(candidate["missing_skills"], "bad")
