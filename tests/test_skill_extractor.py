from utils.skill_extractor import extract_candidate_details, extract_skills


def test_common_words_are_never_skills():
    skills = extract_skills("a an and the of to in for with")
    assert skills == []


def test_finds_real_skills_and_aliases():
    skills = extract_skills("Built ML models with sklearn, Power BI dashboards and a RAG chatbot.")
    for expected in ["Machine Learning", "Scikit-learn", "Power BI", "RAG", "Data Visualization"]:
        assert expected in skills


def test_single_letter_c_only_matches_the_language():
    assert "C" in extract_skills("Programming: Python, SQL, C")
    assert "C" not in extract_skills("Computer science and communication")


def test_git_does_not_match_github():
    skills = extract_skills("My code is on GitHub")
    assert "GitHub" in skills
    assert "Git" not in skills


def test_neural_network_is_not_computer_networks():
    assert "Computer Networks" not in extract_skills("I trained a neural network")


def test_candidate_details():
    text = (
        "Akash Rupnar\n"
        "+91 8329378032 | akash@example.com\n"
        "Diploma in Electronics - 92%\n"
        "B.Tech in Electronics & Telecommunication Engineering\n"
        "Analysed 14 years of mutual fund data with Python and SQL\n"
    )
    details = extract_candidate_details(text)
    assert details["Name"] == "Akash Rupnar"
    assert details["Email"] == "akash@example.com"
    assert details["Phone"] == "+918329378032"
    assert details["Education"].startswith("B.Tech")          # highest degree wins
    assert details["Experience"] == "Fresher"                 # "14 years of data" is not work experience
    assert {"Python", "SQL"} <= set(details["Skills"])


def test_experience_years():
    details = extract_candidate_details("Jane Doe\n3+ years of experience in data analysis")
    assert details["Experience"] == "3 years"
