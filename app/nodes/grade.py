


import os

from dotenv import load_dotenv
from groq import Groq

from app.schemas import CriterionScore, QuestionGrade, QuestionRubric
from app.state import GraderState

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are a strict, fair exam marker.
Grade the student's answer against each rubric criterion separately.
Rules:
- Give marks between 0 and the criterion's max marks.
- "evidence" must be an exact quote from the student's answer, or "" if there is none.
- Never give marks for things not written in the answer.
- "confidence" is a number from 0 to 1: how sure you are about your grading.
Reply with JSON only, in this format:
{"question_id": "...", "scores": [{"criterion": "...", "marks": 0, "evidence": "...", "feedback": "..."}], "total": 0, "confidence": 0.0}"""


def build_prompt(rubric: QuestionRubric, answer: str) -> str:
    criteria = "\n".join(
        f"- {c.name} (max {c.max_marks}): {c.description}" for c in rubric.criteria
    )
    return (
        f"Question ID: {rubric.question_id}\n"
        f"Question: {rubric.question_text}\n"
        f"Model answer: {rubric.model_answer}\n"
        f"Rubric criteria:\n{criteria}\n\n"
        f"Student answer:\n{answer}"
    )


def grade_answer(rubric: QuestionRubric, answer: str) -> QuestionGrade:
    if not answer.strip():
        scores = [
            CriterionScore(
                criterion=c.name, marks=0, evidence="", feedback="No answer given."
            )
            for c in rubric.criteria
        ]
        return QuestionGrade(
            question_id=rubric.question_id, scores=scores, total=0, confidence=1.0
        )

    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(rubric, answer)},
        ],
    )
    grade = QuestionGrade.model_validate_json(response.choices[0].message.content)

    max_by_name = {c.name: c.max_marks for c in rubric.criteria}
    for s in grade.scores:
        s.marks = max(0, min(s.marks, max_by_name.get(s.criterion, s.marks)))
    grade.total = sum(s.marks for s in grade.scores)
    grade.question_id = rubric.question_id
    return grade


def grade_node(state: GraderState) -> dict:
    grades = []
    for rubric in state["rubric"]:
        answer = state["transcripts"].get(rubric.question_id, "")
        g = grade_answer(rubric, answer)
        if rubric.question_id in state.get("needs_review", []):
            g.confidence = 0.0
        grades.append(g)
    return {"grades": grades}




