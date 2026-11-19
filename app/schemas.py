

from pydantic import BaseModel, Field


class RubricCriterion(BaseModel):
    name: str
    max_marks: float
    description: str


class QuestionRubric(BaseModel):
    question_id: str
    question_text: str
    model_answer: str
    criteria: list[RubricCriterion]


class CriterionScore(BaseModel):
    criterion: str
    marks: float
    evidence: str = ""
    feedback: str = ""


class QuestionGrade(BaseModel):
    question_id: str
    scores: list[CriterionScore]
    total: float
    confidence: float = Field(ge=0, le=1)