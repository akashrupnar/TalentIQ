import pandas as pd
import streamlit as st

from utils import database
from utils.ai_features import resume_advice
from utils.config import JOB_DESCRIPTION_DIR
from utils.job_matcher import analyse_match, recommendation
from utils.llm import AIError, is_configured
from utils.skill_extractor import extract_skills
from utils.ui import (
    JOB_ID_KEY,
    JOB_TEXT_KEY,
    cache_key,
    candidate_selector,
    get_job_text,
    score_colour,
    skill_chips,
)

st.title("🎯 Job Matcher")
st.write("Paste a job description. Every uploaded resume is scored against it.")

candidates = database.get_candidates()
if not candidates:
    st.info("No resumes yet. Go to **Upload Resumes** first.")
    st.stop()

# ---------------------------------------------------------------------------
# Job description input
# ---------------------------------------------------------------------------
samples = sorted(JOB_DESCRIPTION_DIR.glob("*.txt"))
if samples:
    names = {path.stem.replace("_", " ").title(): path for path in samples}
    sample_col, button_col = st.columns([3, 1])
    chosen_sample = sample_col.selectbox("Load a sample job description (optional)", ["—"] + list(names))
    button_col.write("")
    button_col.write("")
    if button_col.button("Load sample", disabled=chosen_sample == "—"):
        st.session_state["job_input"] = names[chosen_sample].read_text(encoding="utf-8")
        st.session_state["job_title_input"] = chosen_sample

if "job_input" not in st.session_state:
    st.session_state["job_input"] = get_job_text()

job_title = st.text_input("Job title", key="job_title_input", placeholder="e.g. Research Intern – AI")
job_text = st.text_area("Job description", key="job_input", height=260,
                        placeholder="Paste the full job description here...")

job_skills = extract_skills(job_text)
if job_text.strip():
    st.markdown(f"**Skills found in this job description ({len(job_skills)})**")
    skill_chips(job_skills, "neutral")
    if len(job_skills) < 3:
        st.caption("Few known skills were found, so the score will rely more on overall text similarity.")

if st.button("Match all resumes", type="primary", disabled=not job_text.strip()):
    job_id = database.add_job(job_title, job_text)
    st.session_state[JOB_TEXT_KEY] = job_text
    st.session_state[JOB_ID_KEY] = job_id
    with st.spinner("Scoring resumes..."):
        for candidate in candidates:
            result = analyse_match(candidate["resume_text"], job_text)
            database.save_match_result(candidate["id"], job_id, result)
    st.success(f"Scored {len(candidates)} resume(s).")

current_job_id = st.session_state.get(JOB_ID_KEY)
current_job_text = st.session_state.get(JOB_TEXT_KEY, "")
if not current_job_id or not current_job_text:
    st.stop()

st.divider()

# ---------------------------------------------------------------------------
# Results for all candidates
# ---------------------------------------------------------------------------
all_candidates = database.get_candidates()
candidates = [c for c in all_candidates if c["job_id"] == current_job_id]
st.subheader("📋 Results")

not_scored = len(all_candidates) - len(candidates)
if not_scored:
    st.info(f"{not_scored} resume(s) have not been scored for this job yet. Click **Match all resumes**.")
if not candidates:
    st.stop()

table = pd.DataFrame(
    {
        "Candidate": [c["full_name"] for c in candidates],
        "ATS score (%)": [c["ats_score"] for c in candidates],
        "Skill coverage (%)": [c["skill_coverage"] for c in candidates],
        "Text similarity (%)": [c["text_similarity"] for c in candidates],
        "Matched": [len(c["matched_skills"]) for c in candidates],
        "Missing": [len(c["missing_skills"]) for c in candidates],
        "Status": [recommendation(c["ats_score"])[0] for c in candidates],
    }
)
st.dataframe(
    table,
    hide_index=True,
    column_config={
        "ATS score (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
    },
)

# ---------------------------------------------------------------------------
# Detail for one candidate
# ---------------------------------------------------------------------------
st.divider()
st.subheader("🔍 Candidate detail")
candidate = candidate_selector("Show details for")
result = analyse_match(candidate["resume_text"], current_job_text)
label, level, message = recommendation(result["score"])

score_col, breakdown_col = st.columns([1, 2])
with score_col:
    st.markdown(
        f"""
        <div class="score-card" style="background:{score_colour(result['score'])}">
            <div class="score">{result['score']:.1f}%</div>
            <div class="label">ATS score · {label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with breakdown_col:
    st.metric("Skill coverage (80% weight)",
              f"{result['skill_coverage']:.1f}%",
              help=f"{len(result['matched'])} of {result['job_skill_count']} job skills found in the resume")
    st.metric("Text similarity (20% weight)", f"{result['text_similarity']:.1f}%",
              help="TF-IDF cosine similarity between the resume and the job description")

getattr(st, level)(f"**{label}:** {message}")

col_matched, col_missing = st.columns(2)
with col_matched:
    st.markdown(f"**✅ Matched skills ({len(result['matched'])})**")
    skill_chips(result["matched"], "good")
with col_missing:
    st.markdown(f"**❌ Missing skills ({len(result['missing'])})**")
    skill_chips(result["missing"], "bad")

st.markdown(f"**➕ Other skills in the resume ({len(result['extra'])})**")
skill_chips(result["extra"], "neutral")

# ---------------------------------------------------------------------------
# AI suggestions (a separate button, NOT inside another button)
# ---------------------------------------------------------------------------
st.divider()
st.subheader("🤖 AI suggestions")
key = "advice_" + cache_key(candidate["id"], current_job_text)

if not is_configured():
    st.caption("Add a Gemini API key to enable AI suggestions.")
elif st.button("Get AI resume suggestions"):
    with st.spinner("Gemini is reviewing the resume..."):
        try:
            st.session_state[key] = resume_advice(candidate["resume_text"], current_job_text, result)
        except AIError as error:
            st.error(str(error))

if st.session_state.get(key):
    st.markdown(st.session_state[key])
