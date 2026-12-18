"""Extract plain text from all PDFs and the PPTX in the project folder.

Usage: python _tools/extract_text.py
Output: _extracted/<same relative name>.txt
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_extracted"
OUT.mkdir(exist_ok=True)


def extract_pdf(src: Path, dst: Path) -> None:
    from pypdf import PdfReader

    reader = PdfReader(str(src))
    parts = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            txt = page.extract_text() or ""
        except Exception as exc:  # pragma: no cover
            txt = f"[extract error: {exc}]"
        parts.append(f"\n===== PAGE {i} =====\n{txt}")
    dst.write_text("".join(parts), encoding="utf-8")
    print(f"{src.relative_to(ROOT)} -> {len(reader.pages)} pages")


def extract_pptx(src: Path, dst: Path) -> None:
    from pptx import Presentation

    prs = Presentation(str(src))
    lines = []
    for i, slide in enumerate(prs.slides, start=1):
        lines.append(f"\n===== SLIDE {i} =====")
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    t = "".join(r.text for r in para.runs)
                    if t.strip():
                        lines.append(t)
            if getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    lines.append(" | ".join(c.text for c in row.cells))
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip():
            lines.append("[NOTES] " + slide.notes_slide.notes_text_frame.text)
    dst.write_text("\n".join(lines), encoding="utf-8")
    print(f"{src.relative_to(ROOT)} -> {len(prs.slides)} slides")


def main() -> None:
    targets = sys.argv[1:] if len(sys.argv) > 1 else None
    for src in sorted(ROOT.rglob("*")):
        if "_extracted" in src.parts or "_tools" in src.parts:
            continue
        if src.suffix.lower() not in {".pdf", ".pptx"}:
            continue
        rel = src.relative_to(ROOT)
        rel_key = str(rel.with_suffix("")).lower()  # filtro su path relativo (es. "datasheets")
        if targets and not any(t.lower() in rel_key for t in targets):
            continue
        dst = OUT / rel.with_suffix(".txt")
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            if src.suffix.lower() == ".pdf":
                extract_pdf(src, dst)
            else:
                extract_pptx(src, dst)
        except Exception as exc:
            print(f"FAILED {rel}: {exc}")


if __name__ == "__main__":
    main()
