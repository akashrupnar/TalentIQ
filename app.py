import streamlit as st

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="TalentIQ AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

    /* =========================
       SIDEBAR
       ========================= */

    section[data-testid="stSidebar"] {
    background: #f8fafc;
    border-right: 1px solid #e5e7eb;
}

    section[data-testid="stSidebar"] > div {
        padding-top: 1rem;
    }

    /* Sidebar text */
    section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #1f2937;
}


    /* =========================
       BRAND
       ========================= */

    .brand {
        text-align: center;
        padding: 10px 5px 25px 5px;
    }

    .brand-logo {
        font-size: 42px;
        margin-bottom: 5px;
    }

    .brand-name {
        font-size: 25px;
        font-weight: 800;
        color: #94a3b8;
    }

    .brand-subtitle {
        font-size: 12px;
        color: #94a3b8;
        margin-top: 4px;
    }


    /* =========================
       SIDEBAR SECTION HEADINGS
       ========================= */

    .section-title {
        font-size: 11px;
        font-weight: 700;
        color: #94a3b8;
        letter-spacing: 1px;
        margin-top: 18px;
        margin-bottom: 6px;
        padding-left: 8px;
    }


    /* =========================
       SIDEBAR FOOTER
       ========================= */

    .sidebar-card {
        margin-top: 25px;
        padding: 15px;
        border-radius: 12px;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.08);
        text-align: center;
    }

    .sidebar-card-title {
        color: white;
        font-weight: 700;
        font-size: 13px;
    }

    .sidebar-card-text {
        color: #94a3b8;
        font-size: 11px;
        margin-top: 5px;
    }


    /* =========================
       MAIN PAGE
       ========================= */

    .main-header {
        font-size: 42px;
        font-weight: 800;
        color: #111827;
    }

</style>
""", unsafe_allow_html=True)


# =========================================================
# STREAMLIT PAGES
# =========================================================

home = st.Page(
    "Home.py",
    title="Home",
    icon="🏠"
)

upload_resume = st.Page(
    "pages/2_Upload_Resume.py",
    title="Upload Resume",
    icon="📄"
)

job_description = st.Page(
    "pages/3_Job_Description.py",
    title="Job Matcher",
    icon="🎯"
)

dashboard = st.Page(
    "pages/4_Dashboard.py",
    title="Dashboard",
    icon="📊"
)

reports = st.Page(
    "pages/5_Reports.py",
    title="Reports",
    icon="📑"
)

candidate_ranking = st.Page(
    "pages/6_Candidate_Ranking.py",
    title="Candidate Ranking",
    icon="🏆"
)

resume_advisor = st.Page(
    "pages/7_AI_Resume_Advisor.py",
    title="AI Resume Advisor",
    icon="🤖"
)

interview_preparation = st.Page(
    "pages/8_AI_Interview_Preparation.py",
    title="Interview Preparation",
    icon="🎤"
)

mock_interview = st.Page(
    "pages/8_AI_Mock_Interview.py",
    title="Mock Interview",
    icon="🧑‍💼"
)

resume_rewriter = st.Page(
    "pages/9_AI_Resume_Rewriter.py",
    title="AI Resume Rewriter",
    icon="✍️"
)


# =========================================================
# NAVIGATION
# =========================================================

pg = st.navigation(
    {
        "": [
            home
        ],

        "RESUME": [
            upload_resume,
            resume_advisor,
            resume_rewriter
        ],

        "RECRUITMENT": [
            job_description,
            candidate_ranking,
            dashboard,
            reports
        ],

        "AI INTERVIEW": [
            interview_preparation,
            mock_interview
        ]
    }
)


# =========================================================
# SIDEBAR BRAND
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <div class="brand-logo">🧠</div>
            <div class="brand-name">TalentIQ AI</div>
            <div class="brand-subtitle">
                AI Hiring Intelligence
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="sidebar-card">
            <div class="sidebar-card-title">
                ⚡ AI-Powered Hiring
            </div>
            <div class="sidebar-card-text">
                Smarter screening • Faster hiring
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# RUN PAGE
# =========================================================

pg.run()