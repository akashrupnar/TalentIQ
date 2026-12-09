"""SQLite storage for candidates and job descriptions.

The database file is created automatically the first time the app runs,
so the app also works on a fresh install (for example Streamlit Cloud).
"""

import json
import sqlite3
from contextlib import closing

from utils.config import DATABASE_DIR

DATABASE_PATH = DATABASE_DIR / "talentiq.sqlite3"


def _connect():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the tables if they do not exist yet."""
    with closing(_connect()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name        TEXT,
                email            TEXT,
                phone            TEXT,
                education        TEXT,
                experience       TEXT,
                skills           TEXT,          -- JSON list
                resume_text      TEXT,
                file_name        TEXT,
                file_hash        TEXT UNIQUE,   -- stops the same file being added twice
                resume_path      TEXT,
                ats_score        REAL,
                skill_coverage   REAL,
                text_similarity  REAL,
                matched_skills   TEXT,          -- JSON list
                missing_skills   TEXT,          -- JSON list
                job_id           INTEGER,
                created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scored_at        TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT,
                description  TEXT,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def _row_to_dict(row):
    data = dict(row)
    for key in ("skills", "matched_skills", "missing_skills"):
        data[key] = json.loads(data[key]) if data.get(key) else []
    return data


# ---------------------------------------------------------------------------
# Candidates
# ---------------------------------------------------------------------------

def candidate_exists(file_hash):
    with closing(_connect()) as conn:
        row = conn.execute("SELECT id FROM candidates WHERE file_hash = ?", (file_hash,)).fetchone()
    return row["id"] if row else None


def add_candidate(details, resume_text, file_name, file_hash, resume_path):
    """Save a new candidate and return the new id."""
    with closing(_connect()) as conn, conn:
        cursor = conn.execute(
            """
            INSERT INTO candidates
                (full_name, email, phone, education, experience, skills,
                 resume_text, file_name, file_hash, resume_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                details.get("Name", "Unknown"),
                details.get("Email", ""),
                details.get("Phone", ""),
                details.get("Education", ""),
                details.get("Experience", ""),
                json.dumps(details.get("Skills", [])),
                resume_text,
                file_name,
                file_hash,
                str(resume_path),
            ),
        )
        return cursor.lastrowid


def get_candidates():
    """All candidates, best score first (unscored candidates last)."""
    with closing(_connect()) as conn:
        rows = conn.execute(
            "SELECT * FROM candidates ORDER BY ats_score IS NULL, ats_score DESC, created_at DESC"
        ).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_candidate(candidate_id):
    if candidate_id is None:
        return None
    with closing(_connect()) as conn:
        row = conn.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,)).fetchone()
    return _row_to_dict(row) if row else None


def save_match_result(candidate_id, job_id, result):
    with closing(_connect()) as conn, conn:
        conn.execute(
            """
            UPDATE candidates
            SET ats_score = ?, skill_coverage = ?, text_similarity = ?,
                matched_skills = ?, missing_skills = ?, job_id = ?,
                scored_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                result["score"],
                result["skill_coverage"],
                result["text_similarity"],
                json.dumps(result["matched"]),
                json.dumps(result["missing"]),
                job_id,
                candidate_id,
            ),
        )


def delete_candidate(candidate_id):
    """Delete a candidate and their stored resume file."""
    candidate = get_candidate(candidate_id)
    with closing(_connect()) as conn, conn:
        conn.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    return candidate


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------

def add_job(title, description):
    with closing(_connect()) as conn, conn:
        cursor = conn.execute(
            "INSERT INTO jobs (title, description) VALUES (?, ?)",
            (title or "Untitled role", description),
        )
        return cursor.lastrowid


def get_job(job_id):
    if job_id is None:
        return None
    with closing(_connect()) as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    return dict(row) if row else None


def get_latest_job():
    with closing(_connect()) as conn:
        row = conn.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT 1").fetchone()
    return dict(row) if row else None


# Create tables as soon as this module is imported.
init_db()
