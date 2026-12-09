import streamlit as st

from utils.ai_features import resume_advice
from utils.job_matcher import analyse_match
from utils.llm import AIError
from utils.ui import cache_key, require_ai, require_candidate_and_job, skill_chips

st.title("🤖 AI Resume Advisor")
st.write("Gemini reviews the resume against the job description and suggests improvements.")

require_ai()
candidate, job_text = require_candidate_and_job()
match = analyse_match(candidate["resume_text"], job_text)

c1, c2, c3 = st.columns(3)
c1.metric("ATS score", f"{match['score']:.1f}%")
c2.metric("Matched skills", len(match["matched"]))
c3.metric("Missing skills", len(match["missing"]))
st.markdown("**Missing skills**")
skill_chips(match["missing"], "bad")

key = "advice_" + cache_key(candidate["id"], job_text)

if st.button("Generate AI suggestions", type="primary"):
    with st.spinner("Gemini is reviewing the resume..."):
        try:
            st.session_state[key] = resume_advice(candidate["resume_text"], job_text, match)
        except AIError as error:
            st.error(str(error))

if st.session_state.get(key):
    st.divider()
    st.markdown(st.session_state[key])
    st.download_button("📥 Download feedback", st.session_state[key],
                       f"resume_feedback_{candidate['full_name']}.md", "text/markdown")
