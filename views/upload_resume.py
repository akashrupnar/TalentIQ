import hashlib
import re
from pathlib import Path

import streamlit as st

from utils import database
from utils.config import RESUME_DIR
from utils.resume_parser import ResumeReadError, extract_text
from utils.skill_extractor import extract_candidate_details
from utils.ui import get_active_candidate, set_active_candidate, skill_chips

st.title("📄 Upload Resumes")
st.write("Upload one or more resumes (PDF or DOCX). Each resume is read once and saved.")

RESUME_DIR.mkdir(parents=True, exist_ok=True)


def safe_file_name(name):
    return re.sub(r"[^A-Za-z0-9._ -]", "_", name).strip() or "resume"


# ---------------------------------------------------------------------------
# Upload
# ---------------------------------------------------------------------------
uploaded_files = st.file_uploader(
    "Choose resume files",
    type=["pdf", "docx"],
    accept_multiple_files=True,
)

if uploaded_files and st.button("Process resumes", type="primary"):
    added, skipped = 0, 0

    for uploaded in uploaded_files:
        data = uploaded.getvalue()
        file_hash = hashlib.sha256(data).hexdigest()

        existing_id = database.candidate_exists(file_hash)
        if existing_id:
            skipped += 1
            set_active_candidate(existing_id)
            continue

        file_name = safe_file_name(uploaded.name)
        save_path = RESUME_DIR / f"{file_hash[:8]}_{file_name}"
        save_path.write_bytes(data)

        try:
            text = extract_text(save_path)
        except ResumeReadError as error:
            save_path.unlink(missing_ok=True)
            st.error(f"❌ {error}")
            continue

        fallback = file_name.rsplit(".", 1)[0].replace("_", " ")
        details = extract_candidate_details(text, fallback_name=fallback)
        candidate_id = database.add_candidate(details, text, file_name, file_hash, save_path)
        set_active_candidate(candidate_id)
        added += 1
        st.success(f"✅ {file_name} – {details['Name']} ({len(details['Skills'])} skills found)")

    if added:
        st.success(f"{added} new resume(s) saved.")
    if skipped:
        st.info(f"{skipped} resume(s) were already uploaded and were skipped.")

st.divider()

# ---------------------------------------------------------------------------
# Saved candidates
# ---------------------------------------------------------------------------
candidates = database.get_candidates()
st.subheader(f"📂 Saved resumes ({len(candidates)})")

if not candidates:
    st.info("No resumes uploaded yet.")
    st.stop()

active = get_active_candidate()
st.caption("The **active** candidate is the one used on the AI pages. Click *Make active* to switch.")

for candidate in sorted(candidates, key=lambda c: c["id"], reverse=True):
    is_active = active and candidate["id"] == active["id"]
    with st.container(border=True):
        left, right = st.columns([5, 1])

        with left:
            badge = "  🟢 **Active**" if is_active else ""
            st.markdown(f"### {candidate['full_name']}{badge}")
            st.write(
                f"📧 {candidate['email'] or 'Not found'}  |  📞 {candidate['phone'] or 'Not found'}  |  "
                f"💼 {candidate['experience']}"
            )
            st.write(f"🎓 {candidate['education'] or 'Not found'}")
            st.caption(f"File: {candidate['file_name']}")
            st.markdown(f"**Skills found ({len(candidate['skills'])})**")
            skill_chips(candidate["skills"], "neutral")
            with st.expander("Show extracted resume text"):
                st.text(candidate["resume_text"][:5000])

        with right:
            if candidate["ats_score"] is not None:
                st.metric("ATS score", f"{candidate['ats_score']:.1f}%")
            if not is_active and st.button("Make active", key=f"active_{candidate['id']}"):
                set_active_candidate(candidate["id"])
                st.rerun()
            if st.button("🗑️ Delete", key=f"delete_{candidate['id']}"):
                removed = database.delete_candidate(candidate["id"])
                if removed and removed.get("resume_path"):
                    Path(removed["resume_path"]).unlink(missing_ok=True)
                st.rerun()
