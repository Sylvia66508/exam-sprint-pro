"""Create and validate the three-file Exam Sprint PDF deliverable.

Usage: python scripts/pdf_bundle.py content.json output_dir
The JSON has course, analysis, exercises, and answers (lists of paragraphs).
The script embeds a CJK font and checks that the exercise and answer PDFs stay separate.
"""
import json
import re
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, PageBreak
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


def page_frame(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColorRGB(0.15, 0.15, 0.15)
    canvas.setLineWidth(0.45)
    canvas.line(16*mm, height-12*mm, width-16*mm, height-12*mm)
    canvas.setFont("ExamCJK", 8)
    canvas.drawString(16*mm, height-9*mm, "Exam Sprint Pro · 期末冲刺")
    canvas.drawRightString(width-16*mm, 9*mm, f"第 {doc.page} 页")
    canvas.line(16*mm, 12*mm, width-16*mm, 12*mm)
    canvas.restoreState()


def build(path, title, blocks, kind="report", course="课程"):
    pdfmetrics.registerFont(TTFont("ExamCJK", str(font_path())))
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ExamTitle", parent=styles["Title"], fontName="ExamCJK", alignment=TA_CENTER, fontSize=17 if kind != "report" else 18, leading=23, spaceAfter=8, textColor="#000000")
    body = ParagraphStyle("ExamBody", parent=styles["BodyText"], fontName="ExamCJK", fontSize=10.5, leading=17, spaceAfter=7, textColor="#000000")
    heading = ParagraphStyle("ExamHeading", parent=body, fontSize=12.5, leading=19, spaceBefore=10, spaceAfter=5, textColor="#000000", borderPadding=(2, 0, 2, 5), borderWidth=0, borderColor="#000000")
    question = ParagraphStyle("ExamQuestion", parent=body, fontSize=11, leading=19, spaceAfter=5, firstLineIndent=0)
    answer = ParagraphStyle("ExamAnswer", parent=body, fontSize=10.5, leading=18, spaceAfter=8)
    story = [Paragraph(title, title_style)]
    if kind == "exercise":
        info = Table([[f"姓名：________________", f"班级：________________", f"学号：________________"], [f"考试用时：________ 分钟", f"满分：________ 分", "请在答题区域内作答"]], colWidths=[58*mm, 50*mm, 58*mm])
        info.setStyle(TableStyle([("FONTNAME", (0,0), (-1,-1), "ExamCJK"), ("FONTSIZE", (0,0), (-1,-1), 9), ("LINEBELOW", (0,0), (-1,0), .4, "black"), ("BOTTOMPADDING", (0,0), (-1,-1), 4), ("TOPPADDING", (0,0), (-1,-1), 4)]))
        story += [info, Spacer(1, 5), HRFlowable(width="100%", thickness=.8, color="black"), Spacer(1, 5)]
    elif kind == "answer":
        story += [Paragraph("参考答案、评分点与自评说明", heading), HRFlowable(width="100%", thickness=.8, color="black"), Spacer(1, 5)]
    for block in blocks:
        text = str(block).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if text.startswith("## "):
            story.append(Paragraph(text[3:], heading))
            if kind == "exercise":
                story.append(HRFlowable(width="100%", thickness=.35, color="black", spaceBefore=0, spaceAfter=4))
        else:
            style = question if kind == "exercise" else answer if kind == "answer" else body
            story.append(Paragraph(text, style))
            if kind == "exercise" and re.match(r"^(?:Q|M|H|T|C)\d+", text):
                height = 52 if any(word in text for word in ("证明", "求逆", "综合", "解答")) else 35
                story.append(Spacer(1, height*mm))
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=18*mm, bottomMargin=17*mm, title=title, author="Exam Sprint Pro")
    doc.build(story, onFirstPage=page_frame, onLaterPages=page_frame)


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
    build(analysis, f"{course}｜总结性考点分析", data["analysis"], "report", course)
    build(exercises, f"{course}｜习题册", data["exercises"], "exercise", course)
    build(answers, f"{course}｜答案册与自评", data["answers"], "answer", course)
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
