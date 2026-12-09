"""Compare a resume with a job description and calculate the ATS score.

How the ATS score works (easy to explain in an interview):

    ATS score = 80% x Skill coverage  +  20% x Text similarity

  * Skill coverage  = how many of the job's skills appear in the resume
                      (matched skills / skills required by the job x 100).
                      Skills come from a fixed skill list, so common words
                      like "a" or "and" are never counted. Soft skills and
                      duty-type items (communication, documentation ...)
                      count half, because resumes rarely list them.
  * Text similarity = how similar the two texts are overall, using TF-IDF
                      and cosine similarity (scikit-learn), ignoring common
                      English words.

If no known skills are found in the job description, the score uses only
text similarity.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.skill_extractor import SOFT_SKILLS, extract_skills

SKILL_WEIGHT = 0.8
TEXT_WEIGHT = 0.2
SOFT_SKILL_WEIGHT = 0.5


def text_similarity(resume_text, job_text):
    """TF-IDF cosine similarity between the two texts, from 0 to 100."""
    if not resume_text or not job_text or not resume_text.strip() or not job_text.strip():
        return 0.0
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        vectors = vectorizer.fit_transform([resume_text, job_text])
    except ValueError:  # e.g. the texts contain only stop words
        return 0.0
    return round(float(cosine_similarity(vectors[0], vectors[1])[0][0]) * 100, 1)


def _weight(skill):
    return SOFT_SKILL_WEIGHT if skill in SOFT_SKILLS else 1.0


def analyse_match(resume_text, job_text):
    """Return the full match result for one resume and one job description."""
    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_text))

    matched = sorted(resume_skills & job_skills, key=str.lower)
    missing = sorted(job_skills - resume_skills, key=str.lower)
    extra = sorted(resume_skills - job_skills, key=str.lower)

    similarity = text_similarity(resume_text, job_text)

    if job_skills:
        earned = sum(_weight(skill) for skill in matched)
        possible = sum(_weight(skill) for skill in job_skills)
        skill_coverage = round(earned / possible * 100, 1)
        score = SKILL_WEIGHT * skill_coverage + TEXT_WEIGHT * similarity
    else:
        skill_coverage = 0.0
        score = similarity

    return {
        "score": round(min(score, 100.0), 1),
        "skill_coverage": skill_coverage,
        "text_similarity": similarity,
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "job_skill_count": len(job_skills),
    }


def recommendation(score):
    """Turn a score into a short hiring recommendation: (label, level, message)."""
    if score >= 60:
        return "Shortlist", "success", "Strong match. Recommended for interview."
    if score >= 35:
        return "Review", "warning", "Partial match. Has several key skills; review the missing ones."
    return "Not a fit yet", "error", "Low match. The candidate is missing most key skills for this role."


# Kept so older code that imported these functions still works.
def calculate_match(resume_text, job_text):
    return analyse_match(resume_text, job_text)["score"]


def matched_skills(resume_text, job_text):
    result = analyse_match(resume_text, job_text)
    return result["matched"], result["missing"]
