import pandas as pd
import plotly.express as px
import streamlit as st

from utils import database
from utils.job_matcher import recommendation

st.title("🏆 Candidate Ranking")

job = database.get_latest_job()
candidates = [
    c for c in database.get_candidates()
    if c["ats_score"] is not None and job and c["job_id"] == job["id"]
]
if not candidates:
    st.info("No scored resumes yet. Upload resumes, then run **Job Matcher**.")
    st.stop()

st.caption(f"Ranked against the latest job description: **{job['title']}**")

df = pd.DataFrame(
    {
        "Name": [c["full_name"] for c in candidates],
        "Email": [c["email"] for c in candidates],
        "ATS score (%)": [c["ats_score"] for c in candidates],
        "Matched skills": [", ".join(c["matched_skills"]) for c in candidates],
        "Missing skills": [", ".join(c["missing_skills"]) for c in candidates],
    }
)
df["Status"] = df["ATS score (%)"].apply(lambda score: recommendation(score)[0])
df = df.sort_values("ATS score (%)", ascending=False).reset_index(drop=True)
df.insert(0, "Rank", df["ATS score (%)"].rank(ascending=False, method="min").astype(int))

# Filters
search_col, status_col = st.columns([2, 1])
search = search_col.text_input("🔍 Search by name or skill")
statuses = status_col.multiselect("Status", ["Shortlist", "Review", "Not a fit yet"],
                                  default=["Shortlist", "Review", "Not a fit yet"])

view = df[df["Status"].isin(statuses)]
if search:
    mask = (
        view["Name"].str.contains(search, case=False, na=False)
        | view["Matched skills"].str.contains(search, case=False, na=False)
    )
    view = view[mask]

# Summary
c1, c2, c3 = st.columns(3)
c1.metric("✅ Shortlist", int((df["Status"] == "Shortlist").sum()))
c2.metric("🟡 Review", int((df["Status"] == "Review").sum()))
c3.metric("❌ Not a fit yet", int((df["Status"] == "Not a fit yet").sum()))

st.dataframe(
    view,
    hide_index=True,
    column_config={
        "ATS score (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
    },
)

if len(view):
    chart = px.bar(
        view.head(15),
        x="ATS score (%)",
        y="Name",
        orientation="h",
        color="Status",
        color_discrete_map={"Shortlist": "#16a34a", "Review": "#d97706", "Not a fit yet": "#dc2626"},
        range_x=[0, 100],
        title="Top candidates",
    )
    chart.update_layout(yaxis={"categoryorder": "total ascending"}, height=120 + 40 * min(len(view), 15))
    st.plotly_chart(chart)

st.download_button(
    "📥 Download ranking (CSV)",
    view.to_csv(index=False),
    "candidate_ranking.csv",
    "text/csv",
)
