import streamlit as st

from utils.ai_features import rewrite_resume
from utils.llm import AIError
from utils.ui import cache_key, require_ai, require_candidate_and_job

st.title("✍️ AI Resume Rewriter")
st.write(
    "Gemini rewrites the resume to be clearer and more ATS-friendly for this job. "
    "It is told to use only facts from the original resume – always check the result before using it."
)

require_ai()
candidate, job_text = require_candidate_and_job()

key = "rewrite_" + cache_key(candidate["id"], job_text)

if st.button("Rewrite resume", type="primary"):
    with st.spinner("Gemini is rewriting the resume..."):
        try:
            st.session_state[key] = rewrite_resume(candidate["resume_text"], job_text)
        except AIError as error:
            st.error(str(error))

if st.session_state.get(key):
    original_col, new_col = st.columns(2)
    with original_col:
        st.subheader("Original")
        st.text(candidate["resume_text"][:6000])
    with new_col:
        st.subheader("Rewritten")
        st.markdown(st.session_state[key])
    st.download_button("📥 Download rewritten resume", st.session_state[key],
                       f"resume_rewritten_{candidate['full_name']}.md", "text/markdown")
