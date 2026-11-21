import json

import requests
import streamlit as st

API = "http://127.0.0.1:8000/grade"

DEFAULT_RUBRIC = """[
  {
    "question_id": "Q1",
    "question_text": "What is photosynthesis?",
    "model_answer": "Photosynthesis is the process by which plants use sunlight, water and carbon dioxide to make glucose and oxygen.",
    "criteria": [
      {"name": "Definition", "max_marks": 2, "description": "States that plants make food using sunlight"},
      {"name": "Inputs and outputs", "max_marks": 3, "description": "Mentions water, carbon dioxide, glucose and oxygen"}
    ]
  }
]"""

st.title("Exam Grader")

student_id = st.text_input("Student ID", value="S100")
rubric_text = st.text_area("Rubric (JSON)", value=DEFAULT_RUBRIC, height=300)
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
    with st.spinner("Grading, this can take up to a minute..."):
        try:
            resp = requests.post(API, data=data, files=files, timeout=300)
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
