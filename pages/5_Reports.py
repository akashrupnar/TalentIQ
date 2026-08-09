import streamlit as st
import pandas as pd

from utils.database import (
    get_all_candidates,
    delete_candidate
)

st.set_page_config(
    page_title="Reports",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Candidate Reports")

# Load Data
data = get_all_candidates()

columns = [
    "ID",
    "Name",
    "Email",
    "Phone",
    "Education",
    "Experience",
    "ATS Score",
    "Resume Path",
    "Created At"
]

df = pd.DataFrame(data, columns=columns)

st.metric("Total Candidates", len(df))

st.divider()

search = st.text_input("🔍 Search Candidate")

if search:
    df = df[
        df["Name"].str.contains(search, case=False, na=False)
    ]

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "📥 Download CSV",
    df.to_csv(index=False),
    "candidates.csv",
    "text/csv"
)

st.divider()

st.subheader("Delete Candidate")

if len(df) > 0:

    candidate = st.selectbox(
        "Select Candidate",
        df["Name"]
    )

    if st.button("Delete"):

        candidate_id = int(
            df[df["Name"] == candidate]["ID"].values[0]
        )

        delete_candidate(candidate_id)

        st.success("Candidate Deleted Successfully")

        st.rerun()