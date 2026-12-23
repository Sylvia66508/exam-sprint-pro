import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "exam-sprint-pro" / "scripts"))
from exam_statistics import summarize
from math_verify import verify
from coverage_check import audit
from document_check import check


def load(name):
    return json.loads((HERE / (name + ".json")).read_text("utf-8-sig"))


guide = (HERE / "guide.md").read_text("utf-8-sig")


class SkillTest(unittest.TestCase):
    def test_comparable(self):
        d = summarize(load("papers"))
        self.assertEqual((d["comparable"], d["duplicates"], len(d["missing"]), d["denominator"]), (3,1,2,50))
        self.assertEqual(d["topics"]["求逆"]["share"], .6)

    def test_repeated_topic_and_old_syllabus(self):
        data = load("papers")
        data["papers"].append({"id":"D", "exclude":"旧纲"})
        data["papers"][2]["items"].append(["4","求逆",None,"p2"])
        item = summarize(data)["topics"]["求逆"]
        self.assertEqual((item["count"], item["coverage"]), (4,[3,3]))

    def test_no_samples(self):
        self.assertFalse(summarize({"papers":[]})["topics"])

    def test_unknown_denominator(self):
        data = {"papers":[{"id":"X","items":[["1","概念",None,"p1"]]}]}
        self.assertIsNone(summarize(data)["topics"]["概念"]["share"])

    def test_bad_data(self):
        for field, value in (("total",19), ("items",[["1","x",1,"p1"]]*2),
                             ("items",[["1","x",-1,"p1"]])):
            data = load("papers")
            data["papers"][-1][field] = value
            with self.assertRaises(ValueError):
                summarize(data)

    def test_conflicting_duplicate(self):
        data = load("papers")
        data["papers"][1]["items"][0][1] = "其他"
        with self.assertRaises(ValueError):
            summarize(data)

    def test_math(self):
        self.assertEqual(len(verify(load("math"))), 19)

    def test_incorrect_math(self):
        for case, bad in zip(load("math"), [6, [2], [[1,0],[0,1]]]):
            case["answer"] = bad
            with self.assertRaises(ValueError):
                verify([case])

    def test_bad_scalar(self):
        for v in ("1/0","2+3","x"):
            c = load("math")[0]
            c["answer"] = v
            with self.assertRaises(ValueError):
                verify([c])

    def test_guide(self):
        self.assertEqual(audit(guide, load("scope")), 3)

    def test_corrupted_guide(self):
        for before, after in [("**Q2**","**Q1**"),("卷面20分","卷面21分"),
                              ("#1%20冲刺总览","#invalid"), ("$$","$"),
                              ("**M3**（10 分）","**M3**"),("## 9 ","## 8 ")]:
            with self.subTest(before=before), self.assertRaises(ValueError):
                check(guide.replace(before, after, 1))

    def test_scope(self):
        for key, bad in [("sources",["课件 p999"]),("topics",{"特征值":["Q1"]}),
                         ("topics",{"求逆":["Q99"]})]:
            scope = load("scope")
            scope[key] = bad
            with self.assertRaises(ValueError):
                audit(guide, scope)

    def test_leak(self):
        scope = load("scope")
        with self.assertRaises(ValueError):
            audit(scope["held_out"][0]+"\n"+guide, scope)

    def test_fence(self):
        check(guide+"\n"+chr(96)*3+"python\n## 99 fake\nprint('$')\n"+chr(96)*3)

    def test_markup(self):
        for bad in (guide.replace("卷面20分","",1), guide+"\n|a|b|\n|x|",
                    guide.replace(r"\end{pmatrix}",r"\end{matrix}",1)):
            with self.assertRaises(ValueError):
                check(bad)


if __name__ == "__main__":
    unittest.main()
