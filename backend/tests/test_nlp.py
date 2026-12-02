from app.nlp import extract_skills, match_score, estimate_experience

def test_skill_extraction():
    assert {"Python", "SQL", "React"}.issubset(set(extract_skills("Python SQL React developer")))

def test_experience():
    assert estimate_experience("Worked for 3 years") == "3 years experience"

def test_match_score():
    score = match_score(["Python", "SQL"], ["Python", "SQL", "React"])
    assert 55 <= score <= 60
