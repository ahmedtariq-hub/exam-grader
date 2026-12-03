import json
import os
from pathlib import Path

import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000/grade")
RUBRIC_DIR = Path("rubrics")

st.title("Exam Grader")

rubric_files = sorted(RUBRIC_DIR.glob("*.json"))
if not rubric_files:
    st.error("No rubric files found in the rubrics folder.")
    st.stop()

choice = st.selectbox("Exam", [f.stem for f in rubric_files])
rubric_text = (RUBRIC_DIR / f"{choice}.json").read_text()

with st.expander("Show rubric"):
    st.code(rubric_text, language="json")

student_id = st.text_input("Student ID", value="S100")
uploads = st.file_uploader(
    "Scanned pages (images or PDF)",
    type=["png", "jpg", "jpeg", "pdf"],
    accept_multiple_files=True,
)

if st.button("Grade"):
    if not uploads:
        st.error("Please choose at least one file.")
        st.stop()
    try:
        json.loads(rubric_text)
    except json.JSONDecodeError as e:
        st.error(f"Rubric is not valid JSON: {e}")
        st.stop()

    files = [("files", (u.name, u.getvalue(), u.type)) for u in uploads]
    data = {"student_id": student_id, "rubric_json": rubric_text}
    with st.spinner("Grading, this can take several minutes for long papers..."):
        try:
            resp = requests.post(API, data=data, files=files, timeout=900)
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach the backend. Is uvicorn running?")
            st.stop()

    if resp.status_code != 200:
        st.error(f"Backend error {resp.status_code}")
        st.stop()

    result = resp.json()
    st.success(f"Total marks: {result['total']}")
    if result["needs_review"]:
        st.warning("Needs teacher review: " + ", ".join(result["needs_review"]))
    for g in result["grades"]:
        st.subheader(f"{g['question_id']}: {g['total']} marks (confidence {g['confidence']})")
        st.text(result["transcripts"].get(g["question_id"], ""))
        for s in g["scores"]:
            st.write(f"{s['criterion']}: {s['marks']}. {s['feedback']}")
