import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/grader.db")
REVIEW_THRESHOLD = 0.7


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS students (student_id TEXT PRIMARY KEY)"
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS answers (
                student_id TEXT,
                question_id TEXT,
                transcript TEXT,
                scores_json TEXT,
                ai_total REAL,
                confidence REAL,
                status TEXT,
                teacher_total REAL,
                pages_json TEXT,
                PRIMARY KEY (student_id, question_id)
            )"""
        )
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(answers)")]
        if "pages_json" not in cols:
            conn.execute("ALTER TABLE answers ADD COLUMN pages_json TEXT")


def save_result(student_id, grades, transcripts, pages=None, rubric=None):
    init_db()
    maxes = {
        (q.question_id, c.name): c.max_marks
        for q in (rubric or [])
        for c in q.criteria
    }
    with get_conn() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO students (student_id) VALUES (?)", (student_id,)
        )
        for g in grades:
            status = "pending_review" if g.confidence < REVIEW_THRESHOLD else "auto"
            conn.execute(
                "INSERT OR REPLACE INTO answers "
                "(student_id, question_id, transcript, scores_json, ai_total, "
                "confidence, status, pages_json) VALUES (?,?,?,?,?,?,?,?)",
                (
                    student_id,
                    g.question_id,
                    transcripts.get(g.question_id, ""),
                    json.dumps(
                        [
                            {**s.model_dump(), "max_marks": maxes.get((g.question_id, s.criterion))}
                            for s in g.scores
                        ]
                    ),
                    g.total,
                    g.confidence,
                    status,
                    json.dumps(pages or []),
                ),
            )
