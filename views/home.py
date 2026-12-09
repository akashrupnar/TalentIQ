import streamlit as st

from utils import database
from utils.config import get_gemini_model
from utils.llm import is_configured

st.title("🧠 TalentIQ")
st.subheader("AI-powered resume screening and interview preparation")
st.write(
    "Upload resumes, compare them with a job description, rank candidates by ATS score, "
    "and use Google Gemini to get resume advice and practise interviews."
)

# ---------------------------------------------------------------------------
# Quick stats
# ---------------------------------------------------------------------------
candidates = database.get_candidates()
scored = [c for c in candidates if c["ats_score"] is not None]
latest_job = database.get_latest_job()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Resumes uploaded", len(candidates))
col2.metric("Resumes scored", len(scored))
col3.metric("Best ATS score", f"{max(c['ats_score'] for c in scored):.1f}%" if scored else "–")
col4.metric("AI features", "Ready ✅" if is_configured() else "Key missing ⚠️")

if not is_configured():
    st.warning(
        "Gemini API key not found, so AI pages are switched off. Screening still works. "
        "To enable AI, set the GEMINI_API_KEY environment variable (then restart the app), "
        "or add it under Secrets in Streamlit Cloud."
    )

st.divider()

# ---------------------------------------------------------------------------
# How to use
# ---------------------------------------------------------------------------
st.subheader("How to use")
steps = [
    ("1. Upload resumes", "Add one or more PDF/DOCX resumes. Details and skills are extracted automatically."),
    ("2. Match a job", "Paste a job description. Every resume gets an ATS score with matched and missing skills."),
    ("3. Rank candidates", "See all candidates ranked by score, with a shortlist / review status."),
    ("4. Use the AI assistant", "Get resume advice, a rewritten resume, interview questions and a mock interview."),
]
for column, (title, text) in zip(st.columns(4), steps):
    column.markdown(f'<div class="step"><b>{title}</b><p>{text}</p></div>', unsafe_allow_html=True)

st.write("")
if st.button("Start: upload resumes →", type="primary"):
    st.switch_page("views/upload_resume.py")

st.divider()

with st.expander("How is the ATS score calculated?"):
    st.markdown(
        """
**ATS score = 80% × Skill coverage + 20% × Text similarity**

- **Skill coverage** – TalentIQ has a list of about 90 real skills (Python, SQL, Machine Learning,
  Generative AI, RAG, Power BI ...). It finds which of these skills the job description asks for and
  checks how many appear in the resume: *matched skills ÷ job skills × 100*.
  Soft skills and duty-type items (communication, documentation ...) count half,
  because resumes rarely list them.
- **Text similarity** – the resume and job description are turned into numbers with **TF-IDF**
  and compared with **cosine similarity** (scikit-learn), ignoring common words like "the" and "and".

| Score | Status |
|---|---|
| 60% and above | ✅ Shortlist |
| 35% – 59% | 🟡 Review |
| below 35% | ❌ Not a fit yet |
"""
    )

with st.expander("Tech stack"):
    st.markdown(
        f"""
- **Python**, **Streamlit** (web app), **SQLite** (database)
- **pdfplumber** and **python-docx** (reading resumes)
- **scikit-learn** (TF-IDF and cosine similarity), **pandas**, **Plotly** (charts)
- **Google Gemini API** (AI features) – model: `{get_gemini_model()}`
"""
    )

if latest_job:
    st.caption(f"Last job description used: **{latest_job['title']}**")
