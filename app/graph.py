


from langgraph.graph import END, START, StateGraph

from app.nodes.grade import grade_node
from app.nodes.preprocess import preprocess_node
from app.nodes.review import review_node, route_after_grade
from app.nodes.save import save_node
from app.nodes.split import split_node
from app.nodes.transcribe import transcribe_node
from app.state import GraderState


def build_graph():
    g = StateGraph(GraderState)
    g.add_node("preprocess", preprocess_node)
    g.add_node("transcribe", transcribe_node)
    g.add_node("split", split_node)
    g.add_node("grade", grade_node)
    g.add_node("review", review_node)
    g.add_node("save", save_node)

    g.add_edge(START, "preprocess")
    g.add_edge("preprocess", "transcribe")
    g.add_edge("transcribe", "split")
    g.add_edge("split", "grade")
    g.add_conditional_edges(
        "grade", route_after_grade, {"review": "review", "save": "save"}
    )
    g.add_edge("review", "save")
    g.add_edge("save", END)
    return g.compile()



