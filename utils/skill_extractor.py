import re

SKILLS = [
    "Python",
    "SQL",
    "Power BI",
    "Tableau",
    "Excel",
    "Pandas",
    "NumPy",
    "Matplotlib",
    "Seaborn",
    "Machine Learning",
    "Deep Learning",
    "Statistics",
    "Data Analysis",
    "Streamlit",
    "Git",
    "GitHub",
    "C",
    "C++",
    "Java"
]


def extract_candidate_details(text):

    email = ""
    phone = ""
    name = ""
    education = ""
    experience = "Fresher"
    skills = []

    # Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+', text)

    if email_match:
        email = email_match.group()

    # Phone
    phone_match = re.search(r'(\+91)?\s?[6-9]\d{9}', text)

    if phone_match:
        phone = phone_match.group()

    # Name
    lines = text.split("\n")

    if len(lines) > 0:
        name = lines[0].strip()

    # Education
    education_keywords = [
        "B.Tech",
        "Bachelor",
        "B.E",
        "BE",
        "M.Tech",
        "Engineering",
        "Diploma",
        "Computer Science",
        "Information Technology",
        "Electronics",
        "Mechanical",
        "Civil"
    ]

    for line in lines:
        for keyword in education_keywords:
            if keyword.lower() in line.lower():
                education = line.strip()
                break

        if education:
            break

    # Experience
    exp_match = re.search(
        r'(\d+)\+?\s*(years|year|yrs|yr)',
        text,
        re.IGNORECASE
    )

    if exp_match:
        experience = exp_match.group()

    # Skills
    for skill in SKILLS:
        if skill.lower() in text.lower():
            skills.append(skill)

    # Remove duplicate skills
    skills = list(set(skills))
    skills.sort()

    return {
        "Name": name,
        "Email": email,
        "Phone": phone,
        "Education": education,
        "Experience": experience,
        "Skills": skills
    }