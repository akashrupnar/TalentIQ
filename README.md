# 🧠 TalentIQ – AI-Powered Resume Screening

TalentIQ is a Streamlit web app that helps recruiters and placement teams **screen resumes against a job description**.
It extracts candidate details and skills from PDF/DOCX resumes, calculates an **ATS score**, ranks candidates, and uses
**Google Gemini** to give resume advice, rewrite resumes and run a mock interview.

🔗 **Live demo:** _add your Streamlit link here_

---

## ✨ Features

| Area | What it does |
|---|---|
| 📄 **Upload Resumes** | Upload many PDF/DOCX resumes. Name, email, phone, education, experience and skills are extracted automatically. Duplicate files are detected. |
| 🎯 **Job Matcher** | Paste a job description (or load a sample). Every resume gets an ATS score with matched, missing and extra skills. |
| 🏆 **Candidate Ranking** | All candidates ranked by score with a *Shortlist / Review / Not a fit yet* status, filters, chart and CSV export. |
| 📊 **Dashboard** | Score distribution, most common missing skills, most common skills, and a per-candidate view. |
| 📑 **Reports** | Searchable table of all candidates, CSV download, delete candidates. |
| 🤖 **AI Resume Advisor** | Gemini explains strengths, weaknesses and how to close skill gaps. |
| ✍️ **AI Resume Rewriter** | Gemini rewrites the resume to be ATS-friendly (told never to invent facts). |
| 🎤 **Interview Preparation** | Technical, project, weak-area and HR questions with answer tips. |
| 🧑‍💼 **Mock Interview** | 5-question interview with a score and feedback after every answer, and a final report. |

---

## 📐 How the ATS score works

```
ATS score = 80% × Skill coverage  +  20% × Text similarity
```

- **Skill coverage** – TalentIQ has a fixed list of about 90 skills (Python, SQL, Machine Learning, Generative AI, RAG,
  Power BI ...), each with its different spellings (e.g. *scikit-learn / sklearn*). It finds which skills the job asks for
  and how many appear in the resume. Only real skills are counted, so common words like "a" or "and" never are.
  Soft skills and duty-type items (communication, documentation, literature review ...) count half, because
  resumes rarely list them.
- **Text similarity** – both texts are converted to **TF-IDF** vectors and compared using **cosine similarity**
  (scikit-learn), ignoring common English words.

| Score | Status |
|---|---|
| 60% and above | ✅ Shortlist |
| 35% – 59% | 🟡 Review |
| below 35% | ❌ Not a fit yet |

---

## 🛠️ Tech stack

Python · Streamlit · SQLite · pdfplumber · python-docx · scikit-learn · pandas · Plotly · Google Gemini API (`google-genai`) · pytest

---

## 🚀 Run it on your computer

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac / Linux

# 2. Install the libraries
pip install -r requirements.txt

# 3. Add your Gemini API key (only needed for the AI pages)
setx GEMINI_API_KEY "your-key"   # Windows – then close and reopen the terminal
# export GEMINI_API_KEY="your-key"  # Mac / Linux

# 4. Start the app
streamlit run app.py
```

Get a free Gemini key at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).
**Never put the key in the code.** The app reads it from the environment or from Streamlit secrets.

Optional: set `GEMINI_MODEL` to use a different Gemini model.

## ☁️ Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io) choose **Create app → Deploy a public app from GitHub**.
3. Main file path: **`app.py`**
4. Under **Advanced settings → Secrets** add:
   ```toml
   GEMINI_API_KEY = "your-key"
   ```
5. Deploy.

## 🧪 Tests

```bash
pip install pytest
python -m pytest tests
```

The tests check skill extraction (e.g. "a"/"and" are never skills, "C" only matches the language, "Git" does not match
"GitHub") and the scoring logic.

---

## 📁 Project structure

```text
TalentIQ/
├── app.py                    # entry point: page navigation + styles
├── requirements.txt
├── assets/style.css
├── views/                    # one file per page
│   ├── home.py
│   ├── upload_resume.py
│   ├── job_matcher.py
│   ├── candidate_ranking.py
│   ├── dashboard.py
│   ├── reports.py
│   ├── resume_advisor.py
│   ├── resume_rewriter.py
│   ├── interview_prep.py
│   └── mock_interview.py
├── utils/
│   ├── config.py             # settings (reads the API key safely)
│   ├── database.py           # SQLite storage, created automatically
│   ├── resume_parser.py      # PDF / DOCX text extraction
│   ├── skill_extractor.py    # skill list + candidate details
│   ├── job_matcher.py        # ATS score
│   ├── llm.py                # Gemini wrapper with clear error messages
│   ├── ai_features.py        # all AI prompts
│   └── ui.py                 # shared UI helpers
├── job_descriptions/         # sample job descriptions
├── tests/                    # pytest tests
├── database/                 # created at runtime (not committed)
└── resumes/                  # uploaded resumes (not committed – personal data)
```

---

## ⚠️ Limitations and next steps

- Scanned (image) PDFs have no text; adding OCR would fix this.
- The skill list is fixed; new skills must be added to `utils/skill_extractor.py`.
- Keyword matching can miss skills written in unusual ways; semantic matching with embeddings is a planned improvement.
- AI answers can be wrong – a human should always make the final hiring decision.
- Uploaded resumes are personal data; on a public deployment, use only sample or your own resumes.
