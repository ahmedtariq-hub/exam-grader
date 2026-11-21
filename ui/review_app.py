import json
import os
import sqlite3

import streamlit as st

DB = "data/grader.db"

st.title("Teacher Review")

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
mode = st.radio("Show", ["Pending review only", "All answers"], horizontal=True)
if mode == "All answers":
    rows = conn.execute(
        "SELECT * FROM answers ORDER BY student_id, question_id"
    ).fetchall()
else:
    rows = conn.execute(
        "SELECT * FROM answers WHERE status='pending_review'"
    ).fetchall()

if not rows:
    st.success("Nothing to review.")
    st.stop()

labels = [f"{r['student_id']} - {r['question_id']}" for r in rows]
choice = st.selectbox("Pending answers", labels)
r = rows[labels.index(choice)]

st.subheader("Scan")
pages = json.loads(r["pages_json"]) if r["pages_json"] else []
shown = False
for p in pages:
    if os.path.exists(p):
        st.image(p)
        shown = True
if not shown:
    st.info("No scan image saved for this answer.")

st.subheader("Transcription")
st.text(r["transcript"])
st.caption(f"AI total: {r['ai_total']} | confidence: {r['confidence']}")

scores = json.loads(r["scores_json"])
new_total = 0.0
for i, s in enumerate(scores):
    st.markdown(f"**{s['criterion']}**")
    st.write(s["feedback"])
    mx = s.get("max_marks")
    m = st.number_input(
        f"Marks (max {mx})" if mx is not None else "Marks",
        min_value=0.0,
        max_value=float(mx) if mx is not None else None,
        value=float(s["marks"]),
        step=0.5,
        key=f"{choice}-{i}",
    )
    new_total += m

st.write(f"Teacher total: {new_total}")

if st.button("Approve and save"):
    conn.execute(
        "UPDATE answers SET teacher_total=?, status='reviewed' "
        "WHERE student_id=? AND question_id=?",
        (new_total, r["student_id"], r["question_id"]),
    )
    conn.commit()
    st.success("Saved")
