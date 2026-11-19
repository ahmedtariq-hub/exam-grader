



from app.state import GraderState


def save_node(state: GraderState) -> dict:
    total = sum(g.total for g in state["grades"])
    print(f"Student {state['student_id']}: total marks = {total}")
    return {}


