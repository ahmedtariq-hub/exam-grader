import json
import os

from dotenv import load_dotenv
from groq import Groq

from app.schemas import QuestionRubric

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You help a teacher draft a marking rubric from an exam question paper.
Return JSON only, in this exact shape:
{"questions": [{"question_id": "Q1", "question_text": "...", "model_answer": "...",
 "criteria": [{"name": "...", "max_marks": 0, "description": "..."}]}]}
Rules:
- One entry per question in the paper. Use the ids Q1, Q2, Q3 following the paper's numbering.
- question_text: copy the question from the paper.
- model_answer: a short correct answer that you write.
- criteria: 1 to 4 separate things that earn marks, each with a clear description.
- max_marks: if the paper states the total marks for a question, split exactly that total across the criteria so the criteria marks add up to the stated total.
- If the paper does not state the marks for a question, set every max_marks of that question to 0. Never invent a total."""


def draft_rubric(paper_text: str) -> list[dict]:
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": paper_text},
        ],
    )
    data = json.loads(resp.choices[0].message.content)
    out = []
    for q in data.get("questions", []):
        out.append(QuestionRubric.model_validate(q).model_dump())
    return out
