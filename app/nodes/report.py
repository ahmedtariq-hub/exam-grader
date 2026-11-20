import sqlite3

import pandas as pd

DB = "data/grader.db"
OUT = "data/class_report.xlsx"


def build_report(db_path: str = DB, out_path: str = OUT) -> str:
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(
        "SELECT student_id, question_id, ai_total, teacher_total, status FROM answers",
        conn,
    )
    if df.empty:
        raise SystemExit("No answers in the database yet.")

    df["final"] = df["teacher_total"].fillna(df["ai_total"])
    marks = df.pivot_table(
        index="student_id", columns="question_id", values="final", aggfunc="first"
    )
    marks["Total"] = marks.sum(axis=1)
    marks = marks.reset_index()

    summary = pd.DataFrame(
        {
            "Measure": [
                "Students",
                "Average total",
                "Highest total",
                "Lowest total",
                "Answers reviewed by teacher",
                "Answers waiting for review",
            ],
            "Value": [
                len(marks),
                round(marks["Total"].mean(), 2),
                marks["Total"].max(),
                marks["Total"].min(),
                int((df["status"] == "reviewed").sum()),
                int((df["status"] == "pending_review").sum()),
            ],
        }
    )

    with pd.ExcelWriter(out_path) as writer:
        marks.to_excel(writer, sheet_name="Students", index=False)
        summary.to_excel(writer, sheet_name="Summary", index=False)
    return out_path


if __name__ == "__main__":
    print("Report saved to", build_report())
