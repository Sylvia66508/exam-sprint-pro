"""Exact checks for small numeric matrices and real polynomial roots. No expression parsing."""
import json
import re
import sys
from pathlib import Path
import sympy as sp


def scalar(x):
    if not re.fullmatch(r"-?\d{1,18}(?:/[1-9]\d{0,17})?", str(x)):
        raise ValueError("expected integer or rational")
    return sp.Rational(str(x))


def matrix(rows):
    if not 1 <= len(rows) <= 12 or any(len(r) != len(rows) for r in rows):
        raise ValueError("expected square matrix of order 1..12")
    return sp.Matrix([[scalar(x) for x in row] for row in rows])


def verify(cases):
    passed = []
    if not cases:
        raise ValueError("no checks")
    for item in cases:
        key, op, a, b = (item[k] for k in ("id", "op", "input", "answer"))
        if not key or key in passed:
            raise ValueError("duplicate or empty check ID")
        if op == "det":
            ok = matrix(a).det() == scalar(b)
        elif op == "inverse":
            m = matrix(a)
            ok = matrix(b)*m == sp.eye(m.rows)
        elif op == "roots":
            if not 2 <= len(a) <= 5 or not scalar(a[0]):
                raise ValueError("expected degree 1..4")
            p = sp.Poly.from_list(list(map(scalar, a)), sp.Symbol("x"))
            ok = set(p.real_roots()) == set(map(scalar, b))
        else:
            raise ValueError(f"{key}: unsupported check")
        if not ok:
            raise ValueError(f"{key}: wrong answer")
        passed.append(key)
    return passed


if __name__ == "__main__":
    print("Verified:", *verify(json.loads(Path(sys.argv[1]).read_text("utf-8-sig"))))
