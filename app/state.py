


from typing import TypedDict

from app.schemas import QuestionGrade, QuestionRubric


class GraderState(TypedDict):
    student_id: str
    rubric: list[QuestionRubric]
    transcripts: dict[str, str]
    grades: list[QuestionGrade]
    needs_review: list[str]

    page_images: list[str]
    raw_text: str

    


