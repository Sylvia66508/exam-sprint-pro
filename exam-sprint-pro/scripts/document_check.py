"""Lint a complete Exam Sprint study guide, excluding fenced code."""
import re
import sys
from pathlib import Path
from collections import Counter
from urllib.parse import unquote


def check(text):
    errors, parts, links = [], {}, []
    fence, section, block, exam = "", 0, False, None
    questions, answers = [], []
    columns, mock = None, False
    environments = []
    for i, line in enumerate(text.splitlines(), 1):
        token = re.match(r"^\s*([~]{3,}|[\x60]{3,})", line)
        if fence:
            if line.strip() == fence:
                fence = ""
            continue
        if token:
            fence = token[1]
            continue
        line = re.sub(r"\x60[^\x60]*\x60", "CODE", line)
        if line.startswith("|") and line.rstrip().endswith("|"):
            count = len(re.findall(r"(?<!\\)\|", line))
            if columns and count != columns:
                errors.append(f"L{i} table columns")
            columns = count
        else:
            columns = None
        for kind, name in re.findall(r"\\(begin|end)\{([^{}]+)\}", line):
            if kind == "begin":
                environments.append(name)
            elif not environments or environments.pop() != name:
                errors.append(f"L{i} math environment mismatch")
        if line.startswith("## "):
            title = line[3:].strip()
            section = len(parts)+1
            if not title.startswith(f"{section} ") or title in parts:
                errors.append(f"L{i} heading order")
            parts[title] = []
        elif parts:
            parts[next(reversed(parts))].append(line)
        links.extend(re.findall(r"\]\(#([^)]+)\)", line))
        if line.startswith("### ") or line.startswith("## "):
            if exam and (not exam[2] or abs(exam[0]-exam[1]) > 1e-8):
                errors.append(f"L{i} paper marks mismatch")
            exam = None
            total = re.search(r"卷面\s*(\d+(?:\.\d+)?)\s*分", line)
            if section == 7 and line.startswith("### 模拟卷"):
                mock = True
                if not total:
                    errors.append(f"L{i} mock missing total")
            if total and section == 7:
                exam = [float(total[1]), 0, 0]
        match = re.match(r"^(?:- )?\*\*([A-Z]+[0-9]+)\*\*\s*(.*)", line)
        if match:
            if not match[2].strip() or not 1 <= section <= 8:
                errors.append(f"L{i} invalid question/answer")
            (answers if section == 8 else questions).append(match[1])
            if exam:
                mark = re.match(r"（(\d+(?:\.\d+)?)\s*分）", match[2])
                if not mark:
                    errors.append(f"L{i} missing marks")
                else:
                    exam[1] += float(mark[1])
                    exam[2] += 1
        line = line.replace(r"\$", "")
        if line.count("$$") % 2:
            block = not block
        if line.replace("$$", "").count("$") % 2:
            errors.append(f"L{i} inline math")
    if not mock:
        errors.append("missing mock paper")
    if fence or block or environments:
        errors.append("unclosed code or math")
    if len(parts) != 12 or any(not "".join(v).strip() for v in parts.values()):
        errors.append("expected 12 non-empty sections")
    links = [unquote(s) for s in links]
    if set(parts) != set(links):
        errors.append("TOC mismatch")
    if not questions or Counter(questions) != Counter(answers) or len(set(questions)) != len(questions):
        errors.append(f"question/answer mismatch: {questions} vs {answers}")
    if errors:
        raise ValueError("\n".join(errors))
    return parts


if __name__ == "__main__":
    print("Sections checked:", len(check(Path(sys.argv[1]).read_text("utf-8-sig"))))
