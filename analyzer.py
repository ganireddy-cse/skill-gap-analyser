import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Curated technical skills dictionary (easy to expand anytime)
SKILL_KEYWORDS = [
    "python", "java", "c++", "c", "javascript", "typescript", "sql",
    "postgresql", "mysql", "mongodb", "html", "css", "react", "node.js",
    "flask", "django", "fastapi", "streamlit", "git", "github", "docker",
    "kubernetes", "aws", "azure", "gcp", "linux", "machine learning",
    "deep learning", "nlp", "natural language processing", "computer vision",
    "scikit-learn", "tensorflow", "pytorch", "pandas", "numpy", "matplotlib",
    "power bi", "tableau", "excel", "data structures", "algorithms",
    "oop", "rest api", "graphql", "redis", "ci/cd", "agile", "tailwind css"
]


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_skills(text: str) -> set[str]:
    cleaned = f" {clean_text(text)} "
    found = set()
    for skill in SKILL_KEYWORDS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, cleaned):
            found.add(skill)
    return found


def analyze_skill_gap(user_text: str, job_description: str) -> dict:
    user_clean = clean_text(user_text)
    jd_clean = clean_text(job_description)

    # TF-IDF Cosine Similarity score (0 - 100%)
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform([user_clean, jd_clean])
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    match_score = round(float(similarity) * 100, 1)

    user_skills = extract_skills(user_text)
    jd_skills = extract_skills(job_description)

    matched_skills = sorted(user_skills & jd_skills)
    missing_skills = sorted(jd_skills - user_skills)
    extra_skills = sorted(user_skills - jd_skills)

    # Skill coverage % based on required JD skills
    skill_coverage = (
        round((len(matched_skills) / len(jd_skills)) * 100, 1)
        if jd_skills
        else match_score
    )

    return {
        "match_score": match_score,
        "skill_coverage": skill_coverage,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
    }
