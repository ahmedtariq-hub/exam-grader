

import base64
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from app.state import GraderState

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
VISION_MODEL = "qwen/qwen3.8-27b"

PROMPT = """Transcribe the handwritten exam page exactly as written.
Rules:
- Keep question numbers and labels such as Q1, Ans 2, (a), (b).
- Always copy headings written on their own line, such as Question 1, Question 2, Question 3, exactly as written. Never skip them.
- Do not correct spelling, grammar or wrong answers.
- Write [illegible] for words you cannot read. Do not guess.
- Do not add comments or explanations. Output only the transcription."""


def encode_image(path: str) -> tuple[str, str]:
    ext = Path(path).suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    data = base64.b64encode(Path(path).read_bytes()).decode("utf-8")
    return mime, data


def transcribe_page(path: str) -> str:
    mime, data = encode_image(path)
    response = client.chat.completions.create(
        model=VISION_MODEL,
        temperature=0,
        max_tokens=800,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/{mime};base64,{data}"},
                    },
                ],
            }
        ],
    )
    return response.choices[0].message.content.strip()


def transcribe_node(state: GraderState) -> dict:
    pages = [transcribe_page(p) for p in state["page_images"]]
    return {"raw_text": "\n\n--- page break ---\n\n".join(pages)}


