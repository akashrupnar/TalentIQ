import sqlite3

DATABASE = "database/talentiq.db"


def create_connection():
    return sqlite3.connect(DATABASE)


def create_tables():

    conn = create_connection()
    cursor = conn.cursor()

    # Candidates Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT,
        email TEXT,
        phone TEXT,
        experience TEXT,
        education TEXT,
        ats_score REAL DEFAULT 0,
        resume_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Skills Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS skills(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER,
        skill_name TEXT,
        FOREIGN KEY(candidate_id)
        REFERENCES candidates(id)
    )
    """)

    # Jobs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_title TEXT,
        company TEXT,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Resume Match Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS resume_match(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER,
        job_id INTEGER,
        score REAL,
        FOREIGN KEY(candidate_id)
        REFERENCES candidates(id),
        FOREIGN KEY(job_id)
        REFERENCES jobs(id)
    )
    """)

    conn.commit()
    conn.close()


def save_candidate(
    full_name,
    email,
    phone,
    experience,
    education,
    ats_score,
    resume_path
):

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO candidates
        (
            full_name,
            email,
            phone,
            experience,
            education,
            ats_score,
            resume_path
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        full_name,
        email,
        phone,
        experience,
        education,
        ats_score,
        resume_path
    ))

    conn.commit()
    conn.close()


def get_all_candidates():

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            full_name,
            email,
            phone,
            education,
            experience,
            ats_score,
            resume_path,
            created_at
        FROM candidates
        ORDER BY ats_score DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


def delete_candidate(candidate_id):

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM candidates WHERE id=?",
        (candidate_id,)
    )

    conn.commit()
    conn.close()


def update_ats_score(email, score):

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE candidates
        SET ats_score=?
        WHERE email=?
        """,
        (score, email)
    )

    conn.commit()
    conn.close()