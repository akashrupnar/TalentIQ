import google.generativeai as genai
from utils.config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-3.6-flash")

def interview_question(resume, jd, history=""):

    prompt = f"""
You are an HR interviewer.

Candidate Resume:
{resume}

Job Description:
{jd}

Previous Conversation:
{history}

Ask ONLY ONE interview question.

Do not answer your own question.
"""

    response = model.generate_content(prompt)
    return response.text