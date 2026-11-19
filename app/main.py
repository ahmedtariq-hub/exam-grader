

import json
import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile

from app.graph import build_graph
from app.schemas import QuestionRubric

app = FastAPI(title="Exam Grader")
graph = build_graph()
UPLOAD_DIR = Path("data/raw_scans")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/grade")
def grade_paper(
    student_id: str = Form(...),
    rubric_json: str = Form(...),
    files: list[UploadFile] = File(...),
):
    rubric = [QuestionRubric(**r) for r in json.loads(rubric_json)]

    paths = []
    for f in files:
        suffix = Path(f.filename).suffix.lower()
        path = UPLOAD_DIR / f"{student_id}_{uuid.uuid4().hex[:8]}{suffix}"
        with open(path, "wb") as out:
            shutil.copyfileobj(f.file, out)
        paths.append(str(path))

    result = graph.invoke(
        {
            "student_id": student_id,
            "rubric": rubric,
            "page_images": paths,
            "raw_text": "",
            "transcripts": {},
            "grades": [],
            "needs_review": [],
        }
    )
    return {
        "student_id": student_id,
        "total": sum(g.total for g in result["grades"]),
        "needs_review": result["needs_review"],
        "grades": [g.model_dump() for g in result["grades"]],
        "transcripts": result["transcripts"],
    }




