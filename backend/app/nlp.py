import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
 "python","java","javascript","typescript","react","node.js","flask","django","fastapi",
 "sql","mysql","postgresql","mongodb","html","css","tailwind","c","c++","machine learning",
 "deep learning","nlp","data analysis","pandas","numpy","scikit-learn","tensorflow","pytorch",
 "power bi","tableau","excel","aws","azure","docker","kubernetes","git","rest api","linux",
 "communication","project management","leadership","problem solving","communication skills"
]
DISPLAY = {
    "python": "Python", "java": "Java", "javascript": "JavaScript",
    "typescript": "TypeScript", "react": "React", "node.js": "Node.js",
    "flask": "Flask", "django": "Django", "fastapi": "FastAPI",
    "sql": "SQL", "mysql": "MySQL", "postgresql": "PostgreSQL",
    "mongodb": "MongoDB", "html": "HTML", "css": "CSS",
    "tailwind": "Tailwind CSS", "c": "C", "c++": "C++",
    "machine learning": "Machine Learning", "deep learning": "Deep Learning",
    "nlp": "NLP", "data analysis": "Data Analysis", "pandas": "Pandas",
    "numpy": "NumPy", "scikit-learn": "Scikit-learn", "tensorflow": "TensorFlow",
    "pytorch": "PyTorch", "power bi": "Power BI", "tableau": "Tableau",
    "excel": "Excel", "aws": "AWS", "azure": "Azure", "docker": "Docker",
    "kubernetes": "Kubernetes", "git": "Git", "rest api": "REST API",
    "linux": "Linux", "communication": "Communication",
    "project management": "Project Management", "leadership": "Leadership",
    "problem solving": "Problem Solving", "communication skills": "Communication Skills",
}

def extract_skills(text):
    normalized = re.sub(r"\s+", " ", (text or "").lower())
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, normalized) and DISPLAY[skill.lower()] not in found:
            found.append(DISPLAY[skill.lower()])
    return found

def estimate_experience(text):
    years = [int(x) for x in re.findall(r"(\d{1,2})\s*\+?\s*(?:years?|yrs?)", (text or "").lower())]
    if years:
        return f"{max(years)} years experience"
    if re.search(r"\b(fresher|entry.level|recent graduate|graduate)\b", text or "", re.I):
        return "Fresher / Entry-level"
    return "Not specified"

def summarize(text, skills):
    clean = re.sub(r"\s+", " ", text or "").strip()
    if not clean:
        return "The document was uploaded, but no readable text could be extracted."
    excerpt = clean[:420].rsplit(" ", 1)[0]
    skill_text = ", ".join(skills[:8]) if skills else "no skills from the built-in skill dictionary"
    return f"Resume text was extracted and analysed. Identified skills: {skill_text}. Resume overview: {excerpt}"

def match_score(resume_skills, job_skills, resume_text="", job_description=""):
    wanted = {s.strip().lower() for s in (job_skills or []) if s.strip()}
    have = {s.strip().lower() for s in (resume_skills or []) if s.strip()}
    if not wanted:
        if not resume_text or not job_description:
            return 0
        try:
            return round(float(cosine_similarity(TfidfVectorizer(stop_words="english").fit_transform([resume_text, job_description]))[0,1])*100)
        except ValueError:
            return 0
    overlap = len(wanted & have) / len(wanted)
    # Blend explicit skill overlap with textual similarity when text exists.
    text_score = 0
    if resume_text and job_description:
        try:
            text_score = float(cosine_similarity(TfidfVectorizer(stop_words="english").fit_transform([resume_text, job_description]))[0,1])
        except ValueError:
            pass
    return round(min(100, max(0, overlap * 85 + text_score * 15)))
