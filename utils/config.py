"""App settings.

Secrets are NEVER written in code. The Gemini API key is read from:
  1. an environment variable called GEMINI_API_KEY (on your laptop), or
  2. Streamlit secrets (on Streamlit Community Cloud: App settings -> Secrets).
"""

import os
from pathlib import Path

# Project folders (work no matter which folder you start the app from)
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
RESUME_DIR = BASE_DIR / "resumes"
JOB_DESCRIPTION_DIR = BASE_DIR / "job_descriptions"

DEFAULT_GEMINI_MODEL = "gemini-3.6-flash"


def _read_streamlit_secret(name):
    """Return a value from Streamlit secrets, or None if it is not set."""
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        # No secrets file, or not running inside Streamlit.
        pass
    return None


def get_setting(name, default=None):
    """Read a setting from environment variables first, then Streamlit secrets."""
    value = os.getenv(name) or _read_streamlit_secret(name)
    return value.strip() if value else default


def get_gemini_api_key():
    return get_setting("GEMINI_API_KEY")


def get_gemini_model():
    return get_setting("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)
