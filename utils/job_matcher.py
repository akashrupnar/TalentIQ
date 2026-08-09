import re

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9 ]", " ", text)
    return text


def calculate_match(resume_text, job_text):
    resume_words = set(clean_text(resume_text).split())
    job_words = set(clean_text(job_text).split())

    common = resume_words.intersection(job_words)

    if len(job_words) == 0:
        return 0

    score = (len(common) / len(job_words)) * 100

    return round(score, 2)


def matched_skills(resume_text, job_text):

    resume_words = set(clean_text(resume_text).split())
    job_words = set(clean_text(job_text).split())

    matched = sorted(list(resume_words.intersection(job_words)))
    missing = sorted(list(job_words - resume_words))

    return matched, missing