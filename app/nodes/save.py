from app.db import save_result
from app.state import GraderState


def save_node(state: GraderState) -> dict:
    total = sum(g.total for g in state["grades"])
    save_result(
        state["student_id"],
        state["grades"],
        state["transcripts"],
        state.get("page_images", []),
        state.get("rubric", []),
    )
    print(f"Student {state['student_id']}: total marks = {total} (saved to database)")
    return {}
