import os
import json
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        return None
    return psycopg2.connect(db_url)


def init_db():
    conn = get_connection()
    if not conn:
        return False
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id SERIAL PRIMARY KEY,
                    role_title VARCHAR(150) NOT NULL,
                    match_score REAL NOT NULL,
                    skill_coverage REAL NOT NULL,
                    matched_skills JSONB NOT NULL,
                    missing_skills JSONB NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
        conn.commit()
        return True
    finally:
        conn.close()


def save_analysis(role_title: str, result: dict) -> bool:
    conn = get_connection()
    if not conn:
        return False
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO analyses (role_title, match_score, skill_coverage, matched_skills, missing_skills)
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    role_title.strip() or "Untitled Role",
                    result["match_score"],
                    result["skill_coverage"],
                    json.dumps(result["matched_skills"]),
                    json.dumps(result["missing_skills"]),
                ),
            )
        conn.commit()
        return True
    finally:
        conn.close()


def get_recent_analyses(limit: int = 10) -> list[dict]:
    conn = get_connection()
    if not conn:
        return []
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, role_title, match_score, skill_coverage, matched_skills, missing_skills, created_at
                FROM analyses
                ORDER BY created_at DESC
                LIMIT %s;
                """,
                (limit,),
            )
            rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "role_title": r[1],
                "match_score": r[2],
                "skill_coverage": r[3],
                "matched_skills": r[4],
                "missing_skills": r[5],
                "created_at": r[6].strftime("%Y-%m-%d %H:%M"),
            }
            for r in rows
        ]
    finally:
        conn.close()
