import streamlit as st
from utils.ai_resume_advisor import model

st.set_page_config(
    page_title="AI Resume Rewriter",
    page_icon="📝",
    layout="wide"
)

st.title("📝 AI Resume Rewriter")

resume_text = st.session_state.get("resume_text", "")
job_description = st.session_state.get("job_description", "")

if not resume_text:
    st.warning("Please upload a resume first.")
    st.stop()

if not job_description:
    st.warning("Please calculate the ATS score first.")
    st.stop()

st.write("Generate an ATS-optimized version of your resume.")

if st.button("🚀 Rewrite Resume"):

    with st.spinner("Rewriting your resume using Gemini AI..."):

        prompt = f"""
You are an expert ATS Resume Writer.

Resume:
{resume_text}

Job Description:
{job_description}

Rewrite the resume to improve ATS performance.

Include:

1. Professional Summary
2. Skills Section
3. Project Descriptions
4. Experience Improvements
5. Keywords to Add
6. Final ATS Optimized Resume

Return the response in Markdown.
"""

        response = model.generate_content(prompt)

        st.success("Resume Rewritten Successfully!")

        st.markdown(response.text)