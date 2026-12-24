"""Create and validate the three-file Exam Sprint PDF deliverable.

Usage: python scripts/pdf_bundle.py content.json output_dir
The JSON has course, analysis, exercises, and answers (lists of paragraphs).
The script embeds a CJK font and checks that the exercise and answer PDFs stay separate.
"""
import json
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from pypdf import PdfReader


def font_path():
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttf"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError("A CJK font is required to create the PDF")


def build(path, title, blocks):
    pdfmetrics.registerFont(TTFont("ExamCJK", str(font_path())))
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ExamTitle", parent=styles["Title"], fontName="ExamCJK", alignment=TA_CENTER, fontSize=18, leading=24, spaceAfter=12)
    body = ParagraphStyle("ExamBody", parent=styles["BodyText"], fontName="ExamCJK", fontSize=10.5, leading=17, spaceAfter=7)
    heading = ParagraphStyle("ExamHeading", parent=body, fontSize=13, leading=20, spaceBefore=10, textColor="#17365D")
    story = [Paragraph(title, title_style)]
    for block in blocks:
        text = str(block).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if text.startswith("## "):
            story.append(Paragraph(text[3:], heading))
        else:
            story.append(Paragraph(text, body))
    SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm, title=title, author="Exam Sprint Pro").build(story)


def validate(path, required):
    reader = PdfReader(str(path))
    if len(reader.pages) < 1:
        raise ValueError(f"{path}: no pages")
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    for phrase in required:
        if phrase not in text:
            raise ValueError(f"{path}: missing extracted text {phrase!r}")
    return len(reader.pages), len(text)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: pdf_bundle.py content.json output_dir")
    data = json.loads(Path(sys.argv[1]).read_text("utf-8-sig"))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    course = data.get("course", "课程")
    analysis = out / f"{course}-考点分析.pdf"
    exercises = out / f"{course}-习题册.pdf"
    answers = out / f"{course}-答案册.pdf"
    build(analysis, f"{course}｜总结性考点分析", data["analysis"])
    build(exercises, f"{course}｜习题册", data["exercises"])
    build(answers, f"{course}｜答案册与自评", data["answers"])
    a = validate(analysis, data.get("analysis_required", [course]))
    e = validate(exercises, data.get("exercise_required", [course]))
    r = validate(answers, data.get("answer_required", [course]))
    exercise_text = "\n".join((page.extract_text() or "") for page in PdfReader(str(exercises)).pages)
    for phrase in data.get("exercise_forbidden", []):
        if phrase in exercise_text:
            raise ValueError(f"{exercises}: answer leaked into exercise PDF: {phrase!r}")
    print(json.dumps({"analysis": {"path": str(analysis), "pages": a[0], "characters": a[1]}, "exercises": {"path": str(exercises), "pages": e[0], "characters": e[1]}, "answers": {"path": str(answers), "pages": r[0], "characters": r[1]}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
