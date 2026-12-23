"""Aggregate comparable papers. Unknown marks stay unknown."""
import json
import sys
from collections import defaultdict
from math import isfinite
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def summarize(data):
    papers, excluded, missing = {}, [], []
    topics = defaultdict(lambda: {"papers": set(), "count": 0, "known": 0, "refs": []})
    for paper in data["papers"]:
        key = paper["id"].strip()
        require(key, "empty paper ID")
        if key in papers:
            require(papers[key] == paper, f"{key}: conflicting duplicate")
            continue
        papers[key] = paper
        if paper.get("exclude"):
            excluded.append([key, paper["exclude"]])
            continue
        seen, subtotal, partial = set(), 0, False
        require(paper["items"], f"{key}: empty paper")
        for q, topic, points, page in paper["items"]:
            require(q and q not in seen and topic.strip() and page, f"{key}: invalid item {q}")
            seen.add(q)
            row = topics[topic]
            row["papers"].add(key)
            row["count"] += 1
            ref = f"{key}/{q}@{page}"
            row["refs"].append(ref)
            if points is None:
                partial = True
                missing.append(ref)
            else:
                require(number(points), f"{ref}: invalid points")
                row["known"] += points
                subtotal += points
        total = paper.get("total")
        if total is not None:
            require(number(total) and subtotal <= total + 1e-8 and
                    (partial or abs(subtotal-total) < 1e-8), f"{key}: total mismatch")
    n = len(papers) - len(excluded)
    denominator = sum(t["known"] for t in topics.values())
    for row in topics.values():
        row["coverage"] = [len(row.pop("papers")), n]
        row["share"] = row["known"]/denominator if denominator else None
    return dict(comparable=n, duplicates=len(data["papers"])-len(papers),
                excluded=excluded, missing=missing, denominator=denominator, topics=dict(topics))


if __name__ == "__main__":
    print(json.dumps(summarize(json.loads(Path(sys.argv[1]).read_text("utf-8-sig"))),
                     ensure_ascii=False, indent=2))
