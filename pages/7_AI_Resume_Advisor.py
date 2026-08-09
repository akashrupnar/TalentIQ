import streamlit as st
from utils.ai_resume_advisor import get_ai_suggestions

st.set_page_config(
    page_title="AI Resume Advisor",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Resume Advisor")

resume_text = st.session_state.get("resume_text", "")
job_description = st.session_state.get("job_description", "")
score = st.session_state.get("ats_score", 0)
missing = st.session_state.get("missing_skills", [])

if not resume_text:
    st.warning("Please upload a resume first.")
    st.stop()

if not job_description:
    st.warning("Please calculate the ATS score first.")
    st.stop()

st.metric("ATS Score", f"{score}%")

if st.button("🚀 Generate AI Suggestions"):

    with st.spinner("Gemini AI is analyzing your resume..."):

        suggestions = get_ai_suggestions(
            resume_text,
            job_description,
            score,
            missing
        )

    st.subheader("📋 AI Feedback")

    st.markdown(suggestions)