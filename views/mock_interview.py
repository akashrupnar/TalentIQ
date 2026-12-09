import streamlit as st

from utils.ai_features import mock_interview_feedback, mock_interview_question, mock_interview_summary
from utils.llm import AIError
from utils.ui import require_ai, require_candidate_and_job

TOTAL_QUESTIONS = 5

st.title("🧑‍💼 Mock Interview")
st.write(f"Answer {TOTAL_QUESTIONS} questions. After each answer you get a score and tips.")

require_ai()
candidate, job_text = require_candidate_and_job()

# One interview per candidate; switching candidate starts a fresh interview.
state = st.session_state.setdefault("mock", {})
if state.get("candidate_id") != candidate["id"]:
    state.clear()
    state.update({"candidate_id": candidate["id"], "turns": [], "question": None, "summary": None})


def history_text():
    return "\n\n".join(f"Q{i}: {t['question']}\nA{i}: {t['answer']}" for i, t in enumerate(state["turns"], 1))


def ask_next_question():
    number = len(state["turns"]) + 1
    state["question"] = mock_interview_question(
        candidate["resume_text"], job_text, history_text(), number, TOTAL_QUESTIONS
    )


# ---------------------------------------------------------------------------
# Previous answers
# ---------------------------------------------------------------------------
for number, turn in enumerate(state["turns"], 1):
    with st.chat_message("assistant"):
        st.markdown(f"**Q{number}.** {turn['question']}")
    with st.chat_message("user"):
        st.markdown(turn["answer"])
    with st.chat_message("assistant", avatar="📝"):
        st.markdown(turn["feedback"])

finished = len(state["turns"]) >= TOTAL_QUESTIONS

# ---------------------------------------------------------------------------
# Start / current question
# ---------------------------------------------------------------------------
if not state["turns"] and not state["question"]:
    if st.button("Start interview", type="primary"):
        try:
            with st.spinner("Preparing the first question..."):
                ask_next_question()
            st.rerun()
        except AIError as error:
            st.error(str(error))

elif not finished and state["question"]:
    number = len(state["turns"]) + 1
    st.progress((number - 1) / TOTAL_QUESTIONS, text=f"Question {number} of {TOTAL_QUESTIONS}")
    with st.chat_message("assistant"):
        st.markdown(f"**Q{number}.** {state['question']}")

    with st.form("answer_form", clear_on_submit=True):
        answer = st.text_area("Your answer", height=160)
        submitted = st.form_submit_button("Submit answer", type="primary")

    if submitted:
        if not answer.strip():
            st.warning("Please type an answer first.")
        else:
            try:
                with st.spinner("Checking your answer..."):
                    feedback = mock_interview_feedback(job_text, state["question"], answer)
                    state["turns"].append({"question": state["question"], "answer": answer, "feedback": feedback})
                    state["question"] = None
                    if len(state["turns"]) < TOTAL_QUESTIONS:
                        ask_next_question()
                st.rerun()
            except AIError as error:
                st.error(str(error))

elif not finished and not state["question"]:
    # Happens only if fetching the next question failed earlier.
    if st.button("Get next question", type="primary"):
        try:
            with st.spinner("Preparing the next question..."):
                ask_next_question()
            st.rerun()
        except AIError as error:
            st.error(str(error))

# ---------------------------------------------------------------------------
# Final report
# ---------------------------------------------------------------------------
if finished:
    st.success("Interview complete! 🎉")
    if not state["summary"]:
        with st.spinner("Writing your final report..."):
            try:
                state["summary"] = mock_interview_summary(job_text, history_text())
            except AIError as error:
                st.error(str(error))
    if state["summary"]:
        st.markdown(state["summary"])

if state["turns"] or state["question"]:
    if st.button("Restart interview"):
        state.clear()
        st.rerun()
