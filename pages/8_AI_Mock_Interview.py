import streamlit as st
from utils.ai_mock_interview import interview_question

st.set_page_config(
    page_title="AI Mock Interview",
    page_icon="🎤",
    layout="wide"
)

st.title("🎤 AI Mock Interview")

resume = st.session_state.get("resume_text", "")
job = st.session_state.get("job_description", "")

if not resume:
    st.warning("Please upload a resume first.")
    st.stop()

if not job:
    st.warning("Please calculate the ATS score first.")
    st.stop()

if "history" not in st.session_state:
    st.session_state.history = ""

if "question" not in st.session_state:
    st.session_state.question = interview_question(resume, job)

st.subheader("🤖 Interviewer")

st.info(st.session_state.question)

answer = st.text_area(
    "Your Answer",
    height=200
)

if st.button("Submit Answer"):

    st.session_state.history += f"""

Question:
{st.session_state.question}

Answer:
{answer}

"""

    st.success("Answer submitted successfully.")

    st.session_state.question = interview_question(
        resume,
        job,
        st.session_state.history
    )

    st.rerun()