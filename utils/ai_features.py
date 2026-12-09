"""All Gemini-powered features: prompts live here, pages just call these functions."""

from utils.llm import generate, shorten

HONESTY_RULE = (
    "Only use facts that are in the resume. Never invent experience, companies, "
    "numbers or skills the candidate does not have."
)


def resume_advice(resume_text, job_text, match):
    prompt = f"""
You are an experienced recruiter and ATS resume reviewer.

RESUME:
{shorten(resume_text)}

JOB DESCRIPTION:
{shorten(job_text)}

ATS SCORE: {match['score']}%
MATCHED SKILLS: {', '.join(match['matched']) or 'none'}
MISSING SKILLS: {', '.join(match['missing']) or 'none'}

Give clear, practical feedback using these Markdown headings:
### Strengths
### Weaknesses
### Missing skills and how to learn them
### Specific resume improvements (rewrite 2-3 bullet points as examples)
### Project ideas that would close the gaps
### Interview tips for this role

Use short bullet points. {HONESTY_RULE}
"""
    return generate(prompt)


def rewrite_resume(resume_text, job_text):
    prompt = f"""
You are an expert ATS resume writer.

RESUME:
{shorten(resume_text)}

JOB DESCRIPTION:
{shorten(job_text)}

Rewrite the resume so it is clear and ATS-friendly for this job.
Return Markdown with:
1. A 2-3 line professional summary
2. A skills section (only skills the candidate really has)
3. Improved project / experience bullet points (action verb + what + result)
4. A short list of keywords from the job description the candidate should add
   ONLY if they genuinely have that skill

{HONESTY_RULE}
"""
    return generate(prompt)


def interview_questions(resume_text, job_text, missing_skills):
    prompt = f"""
You are a senior interviewer preparing for an interview.

RESUME:
{shorten(resume_text)}

JOB DESCRIPTION:
{shorten(job_text)}

SKILLS THE CANDIDATE MAY BE WEAK IN: {', '.join(missing_skills) or 'none'}

Create interview preparation material in Markdown:
### Technical questions (8) - based on the skills in the job description
### Project questions (6) - about the projects in the resume
### Questions on weak areas (4) - about the missing skills
### HR / behavioural questions (5)

For every question add one line starting with "Tip:" that explains what a good answer should cover.
"""
    return generate(prompt)


def mock_interview_question(resume_text, job_text, history, question_number, total_questions):
    prompt = f"""
You are a friendly but professional interviewer for this job.

JOB DESCRIPTION:
{shorten(job_text, 6000)}

CANDIDATE RESUME:
{shorten(resume_text, 6000)}

CONVERSATION SO FAR:
{history or 'The interview is just starting.'}

This is question {question_number} of {total_questions}.
Ask exactly ONE new interview question. Mix technical, project and behavioural
questions across the interview and do not repeat earlier questions.
Return only the question text.
"""
    return generate(prompt, temperature=0.7)


def mock_interview_feedback(job_text, question, answer):
    prompt = f"""
You are an interviewer giving quick feedback.

JOB DESCRIPTION (short):
{shorten(job_text, 4000)}

QUESTION: {question}
CANDIDATE ANSWER: {answer}

Reply in Markdown:
**Score:** X/10
**What was good:** one or two bullet points
**How to improve:** one or two bullet points
**Sample strong answer:** 2-3 sentences
"""
    return generate(prompt)


def mock_interview_summary(job_text, history):
    prompt = f"""
You interviewed a candidate for this job:
{shorten(job_text, 4000)}

Full interview:
{history}

Write a short final report in Markdown:
### Overall impression
### Strengths
### Areas to improve
### Final recommendation (Strong hire / Hire / Maybe / Not yet) with one line of reasoning
"""
    return generate(prompt)
