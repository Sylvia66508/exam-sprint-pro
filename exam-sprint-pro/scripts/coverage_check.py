"""Cross-check syllabus topics, actual exercise IDs and evidence locations."""
import json
import sys
import re
from pathlib import Path
from document_check import check


def audit(text, data):
    parts = list(check(text).values())
    guide = "\n".join(parts[3])
    questions = "\n".join(line for group in parts[5:7] for line in group)
    sources = "\n".join(parts[11])
    if not data["topics"]:
        raise ValueError("empty syllabus")
    for name, ids in data["topics"].items():
        if not name.strip() or name not in guide or not ids:
            raise ValueError(f"missing topic or exercise: {name}")
        for key in ids:
            if not re.search(r"^(?:- )?\*\*"+re.escape(key)+r"\*\*", questions, re.M):
                raise ValueError(f"{name}: missing exercise {key}")
    for ref in data["sources"]:
        if not ref.strip() or ref not in sources:
            raise ValueError(f"missing citation: {ref}")
    for fragment in data.get("held_out", []):
        before, sep, after = text.partition("### 预留终测")
        if not sep or fragment in before or fragment not in after.partition("\n## 8 ")[0]:
            raise ValueError("held-out question missing or leaked")
    return len(data["topics"])


if __name__ == "__main__":
    print("Topics checked:", audit(Path(sys.argv[1]).read_text("utf-8-sig"),
                                   json.loads(Path(sys.argv[2]).read_text("utf-8-sig"))))
