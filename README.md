# TalentIQ AI

## AI-Powered Resume Screening & Recruitment System

TalentIQ AI is an AI-powered recruitment platform designed to help recruiters and campus placement teams screen, analyze, compare, and rank candidate resumes against a job description.

The system can process multiple resumes and provide candidate insights, resume analysis, job matching, candidate ranking, and AI-powered interview preparation.

---

## 🚀 Features

### 📄 Resume Management
- Upload multiple candidate resumes
- Supports PDF and DOCX resumes
- Automatic resume text extraction
- Candidate information extraction
- Skills extraction

### 🎯 Job Matching
- Add a Job Description
- Compare candidate resumes with the JD
- Calculate candidate matching/ATS score
- Identify relevant skills

### 🏆 Candidate Ranking
- Rank multiple candidates automatically
- Sort candidates based on matching score
- Identify top candidates
- Support recruitment shortlisting

### 📊 Recruitment Dashboard
- Candidate statistics
- Resume analysis
- Candidate performance
- Recruitment insights
- Visual dashboards

### 🤖 AI Resume Advisor
- Analyze resume quality
- Generate resume improvement suggestions
- Identify missing skills

### ✍️ AI Resume Rewriter
- Generate an ATS-friendly resume
- Improve resume content
- Optimize resume according to the job description

### 🎤 AI Interview Preparation
- Generate interview questions
- Generate questions based on resume and job description
- Help candidates prepare for interviews

### 🧑‍💼 AI Mock Interview
- Simulate interview questions
- Provide interview preparation support

### 📑 Reports
- Generate candidate reports
- View recruitment analysis
- Review candidate information

---

## 🛠️ Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Matplotlib
- SQLite
- Google Gemini API
- PyPDF
- python-docx

---

## 🏗️ Project Structure

```text
TalentIQ/
│
├── app.py
├── Home.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── pages/
│   ├── 2_Upload_Resume.py
│   ├── 3_Job_Description.py
│   ├── 4_Dashboard.py
│   ├── 5_Reports.py
│   ├── 6_Candidate_Ranking.py
│   ├── 7_AI_Resume_Advisor.py
│   ├── 8_AI_Interview_Preparation.py
│   ├── 8_AI_Mock_Interview.py
│   └── 9_AI_Resume_Rewriter.py
│
├── utils/
│   ├── config.py
│   ├── database.py
│   ├── job_matcher.py
│   ├── resume_parser.py
│   ├── skill_extractor.py
│   └── ...
│
├── assets/
├── images/
├── screenshots/
└── models/