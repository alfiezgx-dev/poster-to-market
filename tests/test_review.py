"""Regression cases for the editorial preflight. Run with Python 3.9+."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


here = Path(__file__).resolve().parent
for root in (here, here.parent):
    for folder in (root, root / "skills" / "poster-to-market"):
        script = folder / "scripts" / "review.py"
        if script.is_file():
            sys.path.insert(0, str(script.parent))
            break
    else:
        continue
    break
import review


class BriefTests(unittest.TestCase):
    def setUp(self):
        self.row = {"id": "proof", "master": "final", "facts": ["range"],
                    "en": "Ride up to 80 km with two batteries."}
        self.data = {
            "master": "final", "market": "UK", "audience": "riders",
            "source_zh": "P1 城市车，双电池最高续航80公里。整车载重150公斤。选装后架。",
            "facts": [
                {"id": "range", "source": "双电池最高续航80公里",
                 "allowed": ["up to 80 km"], "required": ["with two batteries"]},
                {"id": "load", "source": "整车载重150公斤",
                 "allowed": ["whole bike load of 150 kg"], "required": []},
                {"id": "model", "source": "P1 城市车",
                 "allowed": ["P1"], "required": ["P1"]},
                {"id": "rack", "source": "选装后架",
                 "allowed": [], "required": ["optional"]}],
            "ban": ["world-leading"], "copy": [self.row]}

    def test_valid(self):
        self.data["extra"] = "untouched"
        self.row["en"] = "Ride up to 80\u00a0km WITH TWO BATTERIES."
        self.assertEqual(review.review(self.data), [])

    def test_numeric_scope(self):
        for claim in ("80 km", "up to 80 km/h", "up to 180 km", "up to 80 KG",
                      "up to 80 km+", "up to 80 km²", "up to 80 miles", "up to 80 km–100 km"):
            with self.subTest(claim=claim):
                self.row["en"] = f"Ride {claim} with two batteries."
                self.assertTrue(review.review(self.data))

    def test_model_partial(self):
        self.row.update(facts=["model"], en="P1 CITY E-BIKE")
        self.assertEqual(review.review(self.data), [])
        for code in ("P10", "P1-L", "P1A", "AP1", "P2", "p1"):
            self.row["en"] = code
            self.assertTrue(review.review(self.data))

    def test_wrong_part(self):
        self.row.update(facts=["load"], en="Front basket load of 150 kg")
        self.assertTrue(review.review(self.data))
        self.row["en"] = "Maximum whole bike load of 150 kg"
        self.assertEqual(review.review(self.data), [])

    def test_borrowing(self):
        self.row.update(facts=["model"], en="P1. Ride up to 80 km with two batteries")
        self.assertTrue(review.review(self.data))

    def test_required(self):
        self.row["en"] = "Ride up to 80 km"
        self.assertTrue(review.review(self.data))
        self.row.update(facts=["rack"], en="Optionally available")
        self.assertTrue(review.review(self.data))

    def test_operators(self):
        self.data["facts"][0].update(allowed=["80"], required=[])
        for claim in ("80 km", "£80", "over 80", "80%", "80+", "80–80", "80-80", "80 to 80"):
            self.row["en"] = claim
            self.assertTrue(review.review(self.data), claim)

    def test_ban_and_han(self):
        for suffix in ("WORLD–LEADING!", "world leading", "车", "，", "。"):
            self.row["en"] = "Ride up to 80 km with two batteries. " + suffix
            self.assertTrue(review.review(self.data))

    def test_provenance(self):
        self.data["facts"][0]["source"] = "另一份文件"
        self.row.update(master="old", facts=["unknown"])
        result = " ".join(review.review(self.data))
        for word in ("source_zh", "master", "unknown"):
            self.assertIn(word, result)

    def test_duplicate_keys(self):
        self.data["copy"].append(dict(self.row))
        self.assertTrue(review.review(self.data))

    def test_bad_rows(self):
        for bad in (None, {}, [], "1", [[]], [{"id": []}]):
            self.assertTrue(review.review({"facts": bad, "copy": bad}))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "brief.json"
            for contents, status in ((json.dumps(self.data), 0), ("{}", 1), ("[", 2)):
                path.write_text(contents, encoding="utf-8")
                run = subprocess.run([sys.executable, "-B", review.__file__, str(path)],
                                     text=True, capture_output=True)
                self.assertEqual(run.returncode, status)
                self.assertNotIn("Traceback", run.stderr)
                if status == 0:
                    self.assertIn("Human review", run.stdout)


if __name__ == "__main__":
    unittest.main()
