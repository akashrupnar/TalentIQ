"""TalentIQ - AI-powered resume screening.

Run with:   streamlit run app.py
"""

import streamlit as st

from utils.config import BASE_DIR

st.set_page_config(
    page_title="TalentIQ",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Shared styles
css = (BASE_DIR / "assets" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# Pages
pages = {
    "": [
        st.Page("views/home.py", title="Home", icon="🏠", default=True),
    ],
    "Screening": [
        st.Page("views/upload_resume.py", title="Upload Resumes", icon="📄"),
        st.Page("views/job_matcher.py", title="Job Matcher", icon="🎯"),
        st.Page("views/candidate_ranking.py", title="Candidate Ranking", icon="🏆"),
        st.Page("views/dashboard.py", title="Dashboard", icon="📊"),
        st.Page("views/reports.py", title="Reports", icon="📑"),
    ],
    "AI Assistant": [
        st.Page("views/resume_advisor.py", title="AI Resume Advisor", icon="🤖"),
        st.Page("views/resume_rewriter.py", title="AI Resume Rewriter", icon="✍️"),
        st.Page("views/interview_prep.py", title="Interview Preparation", icon="🎤"),
        st.Page("views/mock_interview.py", title="Mock Interview", icon="🧑‍💼"),
    ],
}

navigation = st.navigation(pages)

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-name">🧠 TalentIQ</div>
            <div class="brand-subtitle">AI-powered resume screening</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

navigation.run()
