import re

from app.state import GraderState

MARKER = re.compile(
    r"(?im)^\s*(?:q(?:uestion)?|ans(?:wer)?)\s*\.?\s*(\d+)\s*[:.)\-]?"
)
NUMBERED = re.compile(r"(?m)^\s*(\d+)\.\s")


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


def recover_missing(transcripts: dict[str, str], ids: list[str]) -> None:
    """If a question is empty, look for a restart of a numbered list (1. after
    2. or 3.) inside the previous question's text and move the tail over."""
    for i in range(1, len(ids)):
        cur, prev = ids[i], ids[i - 1]
        if transcripts[cur].strip() or not transcripts[prev].strip():
            continue
        text = transcripts[prev]
        seen_higher = False
        cut = None
        for m in NUMBERED.finditer(text):
            n = int(m.group(1))
            if n >= 2:
                seen_higher = True
            elif n == 1 and seen_higher:
                cut = m.start()
                break
        if cut is not None:
            transcripts[cur] = text[cut:].strip()
            transcripts[prev] = text[:cut].strip()


def split_node(state: GraderState) -> dict:
    ids = [r.question_id for r in state["rubric"]]
    raw = state["raw_text"]
    transcripts = split_answers(raw, ids)
    clean = raw.replace("--- page break ---", "\n").strip()
    if clean and not any(transcripts.values()):
        return {"transcripts": {qid: clean for qid in ids}, "needs_review": ids}
    empty = [i for i, q in enumerate(ids) if not transcripts[q].strip()]
    if empty:
        flagged = set()
        for i in empty:
            flagged.add(ids[i])
            if i > 0:
                flagged.add(ids[i - 1])
        recover_missing(transcripts, ids)
        return {"transcripts": transcripts, "needs_review": sorted(flagged)}
    return {"transcripts": transcripts}
