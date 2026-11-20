import sqlite3

THRESHOLD = 0.7

conn = sqlite3.connect("data/grader.db")
rows = conn.execute(
    "SELECT student_id, question_id, ai_total, teacher_total, confidence "
    "FROM answers WHERE teacher_total IS NOT NULL"
).fetchall()

if not rows:
    print("No teacher-marked answers yet.")
    raise SystemExit


def report(name, group):
    if not group:
        print(f"{name}: no answers")
        return
    gaps = [abs(ai - t) for _, _, ai, t, _ in group]
    print(f"{name}: {len(group)} answers, mean absolute error {sum(gaps) / len(gaps):.2f}, largest gap {max(gaps):.2f}")


report("All answers", rows)
report("Confident (>= 0.7)", [r for r in rows if r[4] >= THRESHOLD])
report("Unsure (< 0.7)", [r for r in rows if r[4] < THRESHOLD])
