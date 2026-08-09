import streamlit as st

st.set_page_config(
    page_title="TalentIQ AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 TalentIQ AI")
st.subheader("AI Powered Resume Screening & Recruitment System")

st.markdown("---")

st.header("🚀 Features")

st.markdown("""
✅ Resume Upload & Parsing

✅ ATS Score Calculator

✅ Candidate Dashboard

✅ Candidate Reports

✅ Candidate Ranking

✅ AI Resume Advisor

✅ AI Interview Preparation

✅ AI Mock Interview

✅ AI Resume Rewriter
""")

st.markdown("---")

st.header("🛠 Tech Stack")

col1, col2 = st.columns(2)

with col1:
    st.success("Python")
    st.success("Streamlit")
    st.success("SQLite")

with col2:
    st.success("Gemini AI")
    st.success("Plotly")
    st.success("Pandas")

st.markdown("---")

st.header("📌 About Project")

st.write("""
TalentIQ is an AI-powered recruitment platform that helps HR teams
screen resumes, calculate ATS scores, rank candidates, provide AI
resume suggestions, conduct AI mock interviews, and rewrite resumes
using Google Gemini AI.
""")

st.markdown("---")

st.success("🎉 Welcome to TalentIQ AI Recruitment System")