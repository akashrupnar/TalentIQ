from utils.job_matcher import analyse_match, recommendation

JOB = "We need Python, SQL, Power BI and machine learning skills. Good communication skills required."


def test_perfect_skill_match_scores_high():
    resume = "Skills: Python, SQL, Power BI, Machine Learning. Strong communication skills."
    result = analyse_match(resume, JOB)
    assert result["skill_coverage"] == 100.0
    assert result["missing"] == []
    assert result["score"] >= 70


def test_missing_skills_are_reported():
    result = analyse_match("I know Python and Excel.", JOB)
    assert "Python" in result["matched"]
    assert {"SQL", "Power BI", "Machine Learning"} <= set(result["missing"])
    assert "Excel" in result["extra"]


def test_matched_list_never_contains_common_words():
    result = analyse_match("a an and the python", "a an and the python and sql")
    assert result["matched"] == ["Python"]


def test_empty_inputs_do_not_crash():
    result = analyse_match("", "")
    assert result["score"] == 0


def test_score_is_between_0_and_100():
    result = analyse_match(JOB, JOB)
    assert 0 <= result["score"] <= 100


def test_recommendation_thresholds():
    assert recommendation(85)[0] == "Shortlist"
    assert recommendation(55)[0] == "Review"
    assert recommendation(20)[0] == "Not a fit yet"
