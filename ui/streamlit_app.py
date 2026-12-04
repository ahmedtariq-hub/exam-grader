import json
import os
import re
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000/grade")
BASE = API.rsplit("/", 1)[0]
RUBRIC_DIR = Path("rubrics")
FILE_TYPES = ["png", "jpg", "jpeg", "pdf"]


def grade_page():
    rubric_files = sorted(RUBRIC_DIR.glob("*.json"))
    if not rubric_files:
        st.error("No rubric files found. Create one first.")
        st.stop()

    choice = st.selectbox("Exam", [f.stem for f in rubric_files])
    rubric_text = (RUBRIC_DIR / f"{choice}.json").read_text()

    with st.expander("Show rubric"):
        st.code(rubric_text, language="json")

    student_id = st.text_input("Student ID", value="S100")
    uploads = st.file_uploader(
        "Scanned pages (images or PDF)", type=FILE_TYPES, accept_multiple_files=True
    )

    if st.button("Grade"):
        if not uploads:
            st.error("Please choose at least one file.")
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


def rubric_page():
    st.write(
        "Upload the question paper. The AI drafts a rubric, and you check and "
        "correct it before saving."
    )
    paper = st.file_uploader(
        "Question paper (images or PDF)",
        type=FILE_TYPES,
        accept_multiple_files=True,
        key="paper",
    )

    if st.button("Draft rubric"):
        if not paper:
            st.error("Please choose at least one file.")
            st.stop()
        files = [("files", (u.name, u.getvalue(), u.type)) for u in paper]
        with st.spinner("Reading the paper and drafting the rubric..."):
            try:
                resp = requests.post(f"{BASE}/draft-rubric", files=files, timeout=600)
            except requests.exceptions.ConnectionError:
                st.error("Cannot reach the backend. Is uvicorn running?")
                st.stop()
        if resp.status_code != 200:
            st.error(f"Backend error {resp.status_code}")
            st.stop()
        st.session_state["draft"] = resp.json()
        st.session_state["draft_n"] = st.session_state.get("draft_n", 0) + 1

    draft = st.session_state.get("draft")
    if not draft:
        return
    n = st.session_state.get("draft_n", 0)

    with st.expander("Text the AI read from the paper"):
        st.text(draft["paper_text"])

    edited = []
    for i, q in enumerate(draft["questions"]):
        st.divider()
        qid = st.text_input("Question ID", value=q["question_id"], key=f"id{n}_{i}")
        qtext = st.text_area("Question text", value=q["question_text"], key=f"qt{n}_{i}")
        ans = st.text_area("Model answer", value=q["model_answer"], key=f"ma{n}_{i}")
        df = pd.DataFrame(q["criteria"], columns=["name", "max_marks", "description"])
        crit = st.data_editor(
            df, num_rows="dynamic", use_container_width=True, key=f"cr{n}_{i}"
        )
        crit = crit.fillna({"max_marks": 0, "description": ""})
        crit = crit[crit["name"].notna() & (crit["name"].astype(str).str.strip() != "")]
        criteria = [
            {
                "name": str(r["name"]).strip(),
                "max_marks": float(r["max_marks"]),
                "description": str(r["description"]),
            }
            for r in crit.to_dict("records")
        ]
        st.write(f"Total marks for {qid}: {sum(c['max_marks'] for c in criteria)}")
        edited.append(
            {
                "question_id": qid.strip(),
                "question_text": qtext,
                "model_answer": ans,
                "criteria": criteria,
            }
        )

    st.divider()
    name = st.text_input("Exam name (letters, numbers, - and _ only)", key="exam_name")
    if st.button("Save rubric"):
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name or ""):
            st.error("Exam name may only use letters, numbers, - and _.")
            st.stop()
        path = RUBRIC_DIR / f"{name}.json"
        if path.exists():
            st.error("A rubric with this name already exists. Choose another name.")
            st.stop()
        problems = []
        ids = [q["question_id"] for q in edited]
        if len(set(ids)) != len(ids) or "" in ids:
            problems.append("Question IDs must be filled in and different from each other.")
        for q in edited:
            if not q["criteria"]:
                problems.append(f"{q['question_id']}: no criteria.")
            elif sum(c["max_marks"] for c in q["criteria"]) <= 0:
                problems.append(f"{q['question_id']}: marks add up to 0. Fill in the marks.")
        if problems:
            for p in problems:
                st.error(p)
            st.stop()
        RUBRIC_DIR.mkdir(exist_ok=True)
        path.write_text(json.dumps(edited, indent=2))
        st.success(f"Saved. Choose '{name}' in the Exam list under Grade a paper.")


st.title("Exam Grader")
mode = st.radio("What do you want to do?", ["Grade a paper", "Create rubric"], horizontal=True)
if mode == "Grade a paper":
    grade_page()
else:
    rubric_page()
