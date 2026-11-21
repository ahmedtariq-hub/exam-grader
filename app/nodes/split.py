


import re

from app.state import GraderState

MARKER = re.compile(
    r"(?im)^\s*(?:q(?:uestion)?|ans(?:wer)?)\s*\.?\s*(\d+)\s*[:.)\-]?"
)


def split_answers(raw_text: str, question_ids: list[str]) -> dict[str, str]:
    raw_text = raw_text.replace("--- page break ---", "")
    by_number = {re.sub(r"\D", "", qid): qid for qid in question_ids}
    transcripts = {qid: "" for qid in question_ids}

    matches = list(MARKER.finditer(raw_text))
    for i, m in enumerate(matches):
        qid = by_number.get(m.group(1))
        if not qid:
            continue
        end = matches[i + 1].start() if i + 1 < len(matches) else len(raw_text)
        text = raw_text[m.end():end].strip()
        transcripts[qid] = (transcripts[qid] + "\n" + text).strip()
    return transcripts


def split_node(state: GraderState) -> dict:
    ids = [r.question_id for r in state["rubric"]]
    raw = state["raw_text"]
    transcripts = split_answers(raw, ids)
    clean = raw.replace("--- page break ---", "\n").strip()
    if clean and not any(transcripts.values()):
        return {"transcripts": {qid: clean for qid in ids}, "needs_review": ids}
    return {"transcripts": transcripts}


