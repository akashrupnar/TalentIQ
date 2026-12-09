"""Extract candidate details and skills from resume text.

Skills are found using a fixed SKILL LIST (skill name -> ways it can be written).
Only real skills from this list can ever be matched, so common words such as
"a", "and" or "the" are never treated as skills.
"""

import re

# ---------------------------------------------------------------------------
# Skill list, grouped by category.
# Each skill has a list of aliases (all lowercase) that mean the same thing.
# ---------------------------------------------------------------------------

SKILL_CATEGORIES = {
    "Programming": {
        "Python": ["python"],
        "Java": ["java"],
        "C++": ["c++", "cpp"],
        "JavaScript": ["javascript", "js"],
        "TypeScript": ["typescript"],
        "R": ["r programming", "r language"],
        "Data Structures": ["data structures", "data structure", "dsa"],
        "Algorithms": ["algorithms", "algorithm"],
        "OOP": ["oop", "object oriented programming", "object-oriented programming"],
    },
    "AI & Generative AI": {
        "Artificial Intelligence": ["artificial intelligence", "ai"],
        "Generative AI": ["generative ai", "genai", "gen ai"],
        "Agentic AI": ["agentic ai", "ai agents", "ai agent", "agentic"],
        "LLMs": ["llm", "llms", "large language model", "large language models",
                 "gemini", "gpt", "chatgpt", "openai", "claude"],
        "LLM APIs": ["llm api", "llm apis", "gemini api", "openai api", "claude api"],
        "Prompt Engineering": ["prompt engineering", "prompt design", "prompting"],
        "RAG": ["rag", "retrieval-augmented generation", "retrieval augmented generation"],
        "Multi-Agent Systems": ["multi-agent", "multi agent", "multiagent"],
        "LangChain": ["langchain"],
        "LangGraph": ["langgraph"],
        "CrewAI": ["crewai", "crew ai"],
        "AutoGen": ["autogen"],
        "Vector Databases": ["vector database", "vector databases", "faiss", "chroma", "chromadb", "pinecone"],
        "Embeddings": ["embeddings", "embedding"],
        "Hugging Face": ["hugging face", "huggingface"],
        "NLP": ["nlp", "natural language processing"],
        "Computer Vision": ["computer vision", "opencv"],
    },
    "Machine Learning": {
        "Machine Learning": ["machine learning", "ml"],
        "Deep Learning": ["deep learning", "neural network", "neural networks"],
        "Scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
        "TensorFlow": ["tensorflow"],
        "PyTorch": ["pytorch"],
        "Keras": ["keras"],
        "XGBoost": ["xgboost"],
        "LightGBM": ["lightgbm"],
        "Regression": ["regression"],
        "Classification": ["classification"],
        "Model Evaluation": ["model evaluation"],
        "Feature Engineering": ["feature engineering"],
        "Statistics": ["statistics", "statistical"],
        "Mathematics": ["mathematics", "maths", "math"],
        "Quantitative Methods": ["quantitative methods", "quantitative"],
    },
    "Data & Analytics": {
        "Data Analysis": ["data analysis", "data analytics", "data analyst"],
        "Data Cleaning": ["data cleaning", "data preprocessing", "data wrangling"],
        "EDA": ["eda", "exploratory data analysis"],
        "Data Visualization": ["data visualization", "data visualisation", "dashboards", "dashboard"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "Excel": ["excel", "spreadsheets"],
        "Power BI": ["power bi", "powerbi"],
        "Tableau": ["tableau"],
        "Matplotlib": ["matplotlib"],
        "Seaborn": ["seaborn"],
        "Plotly": ["plotly"],
    },
    "Web & Deployment": {
        "Prototyping": ["prototype", "prototypes", "prototyping"],
        "Web Development": ["web interface", "web interfaces", "web app", "web apps",
                            "web application", "web applications", "web development"],
        "Streamlit": ["streamlit"],
        "Flask": ["flask"],
        "FastAPI": ["fastapi"],
        "Django": ["django"],
        "HTML/CSS": ["html", "css"],
        "React": ["react", "reactjs"],
        "REST APIs": ["rest api", "rest apis", "restful", "api", "apis"],
        "Cloud Deployment": ["cloud deployment", "cloud", "deployment", "deployed", "deploy"],
        "AWS": ["aws", "amazon web services"],
        "Google Cloud": ["gcp", "google cloud"],
        "Azure": ["azure"],
        "Docker": ["docker"],
        "Linux": ["linux"],
    },
    "Databases": {
        "SQL": ["sql"],
        "MySQL": ["mysql"],
        "PostgreSQL": ["postgresql", "postgres"],
        "SQLite": ["sqlite"],
        "MongoDB": ["mongodb"],
    },
    "Tools": {
        "Git": ["git"],
        "GitHub": ["github"],
        "Jupyter": ["jupyter"],
        "VS Code": ["vs code", "vscode"],
    },
    "Systems & Hardware": {
        # (plain "network" is not used: it would also match "neural network")
        "Computer Networks": ["computer networks", "computer network", "networking",
                              "network administration", "network security", "tcp/ip"],
        "Computer Hardware": ["computer hardware", "hardware"],
        "Embedded Systems": ["embedded systems", "embedded"],
        "IoT": ["iot", "internet of things"],
        "Microcontrollers": ["microcontroller", "microcontrollers", "arduino", "stm32"],
    },
    "Research & Soft Skills": {
        "Research": ["research"],
        "Literature Review": ["literature search", "literature review"],
        "Data Collection": ["data collection"],
        "Experiment Design": ["experiment design", "experimental design", "experiments", "a/b testing"],
        "Documentation": ["documentation", "document"],
        "Automation": ["automation", "automate", "automating"],
        "Communication": ["communication skills", "oral communication", "written communication",
                          "written and oral communication", "verbal communication"],
        "Teamwork": ["teamwork", "team player", "works well in teams", "collaboration"],
    },
}

# Skills in this category count for half in the ATS score, because job
# descriptions often list them as duties and resumes rarely spell them out.
SOFT_SKILL_CATEGORY = "Research & Soft Skills"
SOFT_SKILLS = set(SKILL_CATEGORIES[SOFT_SKILL_CATEGORY])

# Single-letter languages need special care: they are matched case-sensitively
# as a stand-alone capital letter (e.g. "Python, SQL, C") so that the letter "c"
# inside normal words is never counted.
CASE_SENSITIVE_SKILLS = {
    "C": re.compile(r"(?<![A-Za-z0-9+#/.\-])C(?![A-Za-z0-9+#/\-])"),
}

# Flat lookup: skill -> category
SKILL_TO_CATEGORY = {
    skill: category
    for category, skills in SKILL_CATEGORIES.items()
    for skill in skills
}
SKILL_TO_CATEGORY["C"] = "Programming"


def _alias_pattern(alias):
    """Build a regex that matches the alias as a whole word/phrase."""
    words = [re.escape(word) for word in alias.split()]
    body = r"[\s\-]+".join(words)
    return re.compile(rf"(?<![a-z0-9+#]){body}(?![a-z0-9+#])")


_SKILL_PATTERNS = {
    skill: [_alias_pattern(alias) for alias in aliases]
    for category in SKILL_CATEGORIES.values()
    for skill, aliases in category.items()
}


def extract_skills(text):
    """Return a sorted list of skills from the skill list that appear in the text."""
    if not text:
        return []

    lower = text.lower()
    found = {
        skill
        for skill, patterns in _SKILL_PATTERNS.items()
        if any(pattern.search(lower) for pattern in patterns)
    }
    for skill, pattern in CASE_SENSITIVE_SKILLS.items():
        if pattern.search(text):
            found.add(skill)

    return sorted(found, key=str.lower)


def group_by_category(skills):
    """{category: [skills]} keeping the category order of SKILL_CATEGORIES."""
    grouped = {}
    for skill in skills:
        grouped.setdefault(SKILL_TO_CATEGORY.get(skill, "Other"), []).append(skill)
    order = list(SKILL_CATEGORIES) + ["Other"]
    return {cat: grouped[cat] for cat in order if cat in grouped}


# ---------------------------------------------------------------------------
# Candidate details
# ---------------------------------------------------------------------------

EMAIL_PATTERN = re.compile(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+")
PHONE_PATTERN = re.compile(r"(?:\+?91[\s\-]?)?[6-9]\d{4}[\s\-]?\d{5}")

# Ordered from highest to lowest degree.
DEGREE_PATTERNS = [
    ("PhD", re.compile(r"\b(ph\.?\s?d|doctorate)\b", re.I)),
    ("Master's", re.compile(r"\b(m\.?\s?tech|m\.?\s?e\.|m\.?\s?sc|mba|mca|master'?s?|post\s?graduate)\b", re.I)),
    ("Bachelor's", re.compile(r"\b(b\.?\s?tech|b\.\s?e\.?|b\.?\s?sc|bca|bba|b\.?\s?com|bachelor'?s?)\b", re.I)),
    ("Diploma", re.compile(r"\bdiploma\b", re.I)),
]

EXPERIENCE_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?"
    r"(?:work\s+|professional\s+|industry\s+|relevant\s+)?experience",
    re.I,
)

HEADING_WORDS = {"resume", "curriculum vitae", "cv", "profile", "bio-data", "biodata"}


def _guess_name(lines, fallback):
    for line in lines[:6]:
        clean = line.strip()
        if not clean or clean.lower() in HEADING_WORDS:
            continue
        if "@" in clean or any(char.isdigit() for char in clean):
            continue
        words = clean.replace(".", " ").split()
        if 1 < len(words) <= 4 and all(word.replace("-", "").isalpha() for word in words):
            return clean.title() if clean.isupper() else clean
    return fallback


def _find_education(lines):
    for label, pattern in DEGREE_PATTERNS:
        for line in lines:
            if pattern.search(line):
                return line.strip()[:150]
    return ""


def _find_experience(text):
    match = EXPERIENCE_PATTERN.search(text)
    if match:
        years = float(match.group(1))
        years_text = f"{years:g}"
        return f"{years_text} year{'s' if years != 1 else ''}"
    return "Fresher"


def extract_candidate_details(text, fallback_name="Unknown"):
    """Pull name, email, phone, education, experience and skills from resume text."""
    text = text or ""
    lines = [line for line in text.splitlines() if line.strip()]

    email = EMAIL_PATTERN.search(text)
    phone = PHONE_PATTERN.search(text)

    return {
        "Name": _guess_name(lines, fallback_name),
        "Email": email.group() if email else "",
        "Phone": re.sub(r"[\s\-]", "", phone.group()) if phone else "",
        "Education": _find_education(lines),
        "Experience": _find_experience(text),
        "Skills": extract_skills(text),
    }
