import google.generativeai as genai

# Paste your Gemini API key here
API_KEY = "AQ.Ab8RN6K1JWmfnXCaL1gxs6qFakVbRgh2Nzub4OC9R4E-s1NqNQ"

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-3.6-flash")

def get_ai_suggestions(resume_text, job_description, ats_score, missing_skills):

    prompt = f"""
You are an expert HR recruiter and ATS Resume Reviewer.

Resume:
{resume_text}

Job Description:
{job_description}

ATS Score:
{ats_score}%

Missing Skills:
{', '.join(missing_skills)}

Give professional feedback in the following format.

1. Resume Strengths
2. Resume Weaknesses
3. Missing Skills
4. Resume Improvements
5. Recommended Projects
6. Recommended Certifications
7. Interview Preparation Tips

Keep the answer concise and use bullet points.
"""

    response = model.generate_content(prompt)

    return response.text