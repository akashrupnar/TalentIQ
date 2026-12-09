import streamlit as st

from utils.ai_features import interview_questions
from utils.job_matcher import analyse_match
from utils.llm import AIError
from utils.ui import cache_key, require_ai, require_candidate_and_job

st.title("🎤 Interview Preparation")
st.write("Questions based on the job description, the candidate's projects and their weak areas – with tips.")

require_ai()
candidate, job_text = require_candidate_and_job()
match = analyse_match(candidate["resume_text"], job_text)

key = "questions_" + cache_key(candidate["id"], job_text)

if st.button("Generate interview questions", type="primary"):
    with st.spinner("Gemini is preparing questions..."):
        try:
            st.session_state[key] = interview_questions(candidate["resume_text"], job_text, match["missing"])
        except AIError as error:
            st.error(str(error))

if st.session_state.get(key):
    st.divider()
    st.markdown(st.session_state[key])
    st.download_button("📥 Download questions", st.session_state[key],
                       f"interview_questions_{candidate['full_name']}.md", "text/markdown")
