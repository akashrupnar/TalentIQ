from pathlib import Path

import pandas as pd
import streamlit as st

from utils import database
from utils.job_matcher import recommendation

st.title("📑 Reports")

candidates = database.get_candidates()
if not candidates:
    st.info("No resumes yet. Go to **Upload Resumes** first.")
    st.stop()

df = pd.DataFrame(
    {
        "ID": [c["id"] for c in candidates],
        "Name": [c["full_name"] for c in candidates],
        "Email": [c["email"] for c in candidates],
        "Phone": [c["phone"] for c in candidates],
        "Education": [c["education"] for c in candidates],
        "Experience": [c["experience"] for c in candidates],
        "Skills": [", ".join(c["skills"]) for c in candidates],
        "ATS score (%)": [c["ats_score"] for c in candidates],
        "Status": [recommendation(c["ats_score"])[0] if c["ats_score"] is not None else "Not scored"
                   for c in candidates],
        "File": [c["file_name"] for c in candidates],
        "Uploaded": [c["created_at"] for c in candidates],
    }
)

st.metric("Total candidates", len(df))

search = st.text_input("🔍 Search by name, email or skill")
view = df
if search:
    mask = (
        df["Name"].str.contains(search, case=False, na=False)
        | df["Email"].str.contains(search, case=False, na=False)
        | df["Skills"].str.contains(search, case=False, na=False)
    )
    view = df[mask]

st.dataframe(view, hide_index=True)

st.download_button("📥 Download report (CSV)", view.to_csv(index=False), "candidates_report.csv", "text/csv")

st.divider()
st.subheader("Delete a candidate")

labels = {row.ID: f"#{row.ID} – {row.Name} ({row.File})" for row in df.itertuples()}
to_delete = st.selectbox("Select candidate", list(labels), format_func=labels.get)
confirm = st.checkbox("Yes, delete this candidate and their resume file")

if st.button("Delete", disabled=not confirm):
    removed = database.delete_candidate(int(to_delete))
    if removed and removed.get("resume_path"):
        Path(removed["resume_path"]).unlink(missing_ok=True)
    st.success("Candidate deleted.")
    st.rerun()
