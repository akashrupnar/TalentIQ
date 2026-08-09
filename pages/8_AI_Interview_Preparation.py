import streamlit as st
from utils.ai_resume_advisor import model

st.set_page_config(
    page_title="AI Interview Preparation",
    page_icon="🎤",
    layout="wide"
)

st.title("🎤 AI Interview Preparation")

resume_text = st.session_state.get("resume_text", "")
job_description = st.session_state.get("job_description", "")

if not resume_text:
    st.warning("Please upload a resume first.")
    st.stop()

if not job_description:
    st.warning("Please calculate the ATS score first.")
    st.stop()

st.write("Generate interview questions based on your resume and the job description.")

if st.button("🚀 Generate Interview Questions"):

    with st.spinner("Generating interview questions..."):

        prompt = f"""
You are a Senior Technical Interviewer.

Resume:
{resume_text}

Job Description:
{job_description}

Generate:

1. 10 Technical Questions
2. 5 SQL Questions
3. 5 Python Questions
4. 5 Power BI Questions
5. 5 HR Questions
6. 5 Project-Based Questions about the resume

Format the answer using Markdown headings and bullet points.
"""

        response = model.generate_content(prompt)

        st.success("Interview Questions Generated Successfully!")

        st.markdown(response.text)