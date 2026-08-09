import streamlit as st
import pandas as pd
from utils.database import get_all_candidates

st.set_page_config(
    page_title="Candidate Ranking",
    page_icon="🏆",
    layout="wide"
)

st.title("🏆 Candidate Ranking")

data = get_all_candidates()

if not data:
    st.warning("No candidates found.")
    st.stop()

df = pd.DataFrame(
    data,
    columns=[
        "ID",
        "Name",
        "Email",
        "Phone",
        "Education",
        "Experience",
        "ATS Score",
        "Resume",
        "Created At"
    ]
)

# Rank
df["Rank"] = df["ATS Score"].rank(
    ascending=False,
    method="dense"
).astype(int)

df = df.sort_values("ATS Score", ascending=False)

# Status
def status(score):
    if score >= 80:
        return "✅ Selected"
    elif score >= 60:
        return "🟡 Review"
    else:
        return "❌ Rejected"

df["Status"] = df["ATS Score"].apply(status)

search = st.text_input("🔍 Search Candidate")

if search:
    df = df[df["Name"].str.contains(search, case=False)]

st.dataframe(
    df[
        [
            "Rank",
            "Name",
            "Email",
            "ATS Score",
            "Status"
        ]
    ],
    use_container_width=True
)

csv = df.to_csv(index=False)

st.download_button(
    "📥 Download Ranking CSV",
    csv,
    "candidate_ranking.csv",
    "text/csv"
)