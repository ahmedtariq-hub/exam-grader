from pathlib import Path

import cv2
import pymupdf

from app.state import GraderState

PROCESSED_DIR = Path("data/processed")
MAX_SIDE = 2000


def pdf_to_images(pdf_path: str) -> list[str]:
    paths = []
    doc = pymupdf.open(pdf_path)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=200)
        out = PROCESSED_DIR / f"{Path(pdf_path).stem}_p{i + 1}.png"
        pix.save(str(out))
        paths.append(str(out))
    return paths


def clean_image(path: str) -> str:
    img = cv2.imread(path)
    if img is None:
        return path
    h, w = img.shape[:2]
    scale = MAX_SIDE / max(h, w)
    if scale < 1:
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.fastNlMeansDenoising(gray, None, 10)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)
    out = PROCESSED_DIR / f"{Path(path).stem}_clean.png"
    cv2.imwrite(str(out), gray)
    return str(out)


def preprocess_node(state: GraderState) -> dict:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = []
    for p in state["page_images"]:
        if p.lower().endswith(".pdf"):
            for img in pdf_to_images(p):
                cleaned.append(clean_image(img))
        else:
            cleaned.append(clean_image(p))
    return {"page_images": cleaned}
