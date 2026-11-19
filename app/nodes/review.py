


from app.state import GraderState

CONFIDENCE_THRESHOLD = 0.7


def route_after_grade(state: GraderState) -> str:
    low = any(g.confidence < CONFIDENCE_THRESHOLD for g in state["grades"])
    return "review" if low else "save"


def review_node(state: GraderState) -> dict:
    flagged = [
        g.question_id for g in state["grades"] if g.confidence < CONFIDENCE_THRESHOLD
    ]
    return {"needs_review": flagged}


