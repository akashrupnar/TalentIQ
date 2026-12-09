"""Small UI helpers shared by all pages."""

import hashlib
import html

import streamlit as st

from utils import database
from utils.llm import is_configured

ACTIVE_CANDIDATE_KEY = "active_candidate_id"
JOB_TEXT_KEY = "job_text"
JOB_ID_KEY = "job_id"


# ---------------------------------------------------------------------------
# Skill chips
# ---------------------------------------------------------------------------

def skill_chips(skills, kind="neutral"):
    """Show skills as small coloured tags. kind: good, bad or neutral."""
    if not skills:
        st.caption("None")
        return
    chips = "".join(
        f'<span class="chip chip-{kind}">{html.escape(skill)}</span>' for skill in skills
    )
    st.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)


def score_colour(score):
    if score is None:
        return "#94a3b8"
    if score >= 60:
        return "#16a34a"
    if score >= 35:
        return "#d97706"
    return "#dc2626"


# ---------------------------------------------------------------------------
# Active candidate and job description
# ---------------------------------------------------------------------------

def get_active_candidate():
    candidate = database.get_candidate(st.session_state.get(ACTIVE_CANDIDATE_KEY))
    if candidate:
        return candidate
    # Fall back to the most recently uploaded candidate.
    candidates = database.get_candidates()
    if candidates:
        latest = max(candidates, key=lambda c: c["id"])
        st.session_state[ACTIVE_CANDIDATE_KEY] = latest["id"]
        return latest
    return None


def set_active_candidate(candidate_id):
    st.session_state[ACTIVE_CANDIDATE_KEY] = candidate_id


def candidate_selector(label="Candidate"):
    """A dropdown to choose the active candidate. Returns the candidate or None."""
    candidates = database.get_candidates()
    if not candidates:
        return None

    active = get_active_candidate()
    ids = [c["id"] for c in candidates]
    names = {c["id"]: f"{c['full_name']}  ({c['file_name']})" for c in candidates}
    index = ids.index(active["id"]) if active and active["id"] in ids else 0

    chosen = st.selectbox(label, ids, index=index, format_func=names.get)
    set_active_candidate(chosen)
    return database.get_candidate(chosen)


def get_job_text():
    """Job description from this session, or the last one saved in the database."""
    text = st.session_state.get(JOB_TEXT_KEY, "")
    if text:
        return text
    latest = database.get_latest_job()
    if latest:
        st.session_state[JOB_TEXT_KEY] = latest["description"]
        st.session_state[JOB_ID_KEY] = latest["id"]
        return latest["description"]
    return ""


# ---------------------------------------------------------------------------
# Guards used by AI pages
# ---------------------------------------------------------------------------

def require_candidate_and_job():
    """Stop the page with a helpful message if something is missing."""
    candidate = candidate_selector()
    if not candidate:
        st.info("No resumes yet. Go to **Upload Resume** first.")
        st.stop()

    job_text = get_job_text()
    if not job_text:
        st.info("No job description yet. Go to **Job Matcher**, paste a job description and run the match.")
        st.stop()
    return candidate, job_text


def require_ai():
    if not is_configured():
        st.warning(
            "AI features need a Gemini API key. Set the **GEMINI_API_KEY** environment variable "
            "on your computer (then restart), or add it under **Secrets** in Streamlit Cloud."
        )
        st.stop()


def cache_key(*parts):
    """Short key so AI answers are remembered for the same candidate + job."""
    joined = "|".join(str(part) for part in parts)
    return hashlib.sha1(joined.encode("utf-8")).hexdigest()[:12]
