import streamlit as st

from utils.job_matcher import calculate_match, matched_skills
from utils.database import update_ats_score
from utils.ai_resume_advisor import get_ai_suggestions

st.set_page_config(
    page_title="Job Description Matcher",
    page_icon="📋",
    layout="wide"
)

st.title("📋 Job Description Matcher")

st.write("Paste the Job Description and compare it with the uploaded resume.")

# -------------------------
# Resume Text
# -------------------------

resume_text = st.session_state.get("resume_text", "")

st.text_area(
    "Resume Text",
    value=resume_text,
    height=250,
    disabled=True
)

# -------------------------
# Job Description
# -------------------------

job_text = st.text_area(
    "Job Description",
    height=250,
    placeholder="Paste the Job Description here..."
)

# -------------------------
# Calculate ATS
# -------------------------

if st.button("Calculate ATS Score"):

    if resume_text and job_text:

        # ATS Score
        score = calculate_match(resume_text, job_text)

        # Matched & Missing Skills
        matched, missing = matched_skills(resume_text, job_text)

        # Save into Session State
        st.session_state["score"] = score
        st.session_state["ats_score"] = score
        st.session_state["matched"] = matched
        st.session_state["missing"] = missing
        st.session_state["matched_skills"] = matched
        st.session_state["missing_skills"] = missing
        st.session_state["job_description"] = job_text

        # Update Database
        candidate = st.session_state.get("candidate", {})

        if candidate:
            update_ats_score(
                candidate["Email"],
                score
            )

        # -------------------------
        # ATS Score
        # -------------------------

        st.subheader("📊 ATS Score")

        st.success(f"ATS Match Score : {score}%")

        st.progress(score / 100)

        # -------------------------
        # Matched Skills
        # -------------------------

        st.subheader("✅ Matched Skills")

        if matched:

            for skill in matched:
                st.success(skill)

        else:

            st.warning("No matched skills found.")

        # -------------------------
        # Missing Skills
        # -------------------------

        st.subheader("❌ Missing Skills")

        if missing:

            for skill in missing:
                st.error(skill)

        else:

            st.success("No missing skills.")

        # -------------------------
        # Recommendation
        # -------------------------

        st.subheader("💡 HR Recommendation")

        if score >= 80:

            st.success(
                "Excellent candidate. Strongly Recommended for Interview."
            )

        elif score >= 60:

            st.warning(
                "Good candidate. Recommended after Technical Evaluation."
            )

        else:

            st.error(
                "Candidate needs to improve missing skills."
            )

        # -------------------------
        # AI Suggestions
        # -------------------------

        if st.button("🤖 Get AI Resume Suggestions"):

            with st.spinner("Gemini AI is analyzing the resume..."):

                suggestions = get_ai_suggestions(
                    resume_text,
                    job_text,
                    score,
                    missing
                )

            st.subheader("🤖 AI Resume Suggestions")

            st.markdown(suggestions)

    else:

        st.warning("Please upload a resume and enter the Job Description.")