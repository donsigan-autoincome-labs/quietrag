"""Run from the tool folder: python -m unittest discover -s tests"""
import json
import shutil
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from quietrag.engine import build_index, search, tokenize  # noqa: E402


class Expected(unittest.TestCase):
    def test_decomposed_korean_matches(self):
        text = "휴가 규정"
        nfd = unicodedata.normalize("NFD", text)
        self.assertNotEqual(nfd, text)
        self.assertEqual(tokenize(nfd), tokenize(text))
        self.assertEqual(tokenize(nfd), ["휴가", "규정"])

    def test_questions_find_expected_file(self):
        cases = json.loads((ROOT / "tests" / "expected.json").read_text(encoding="utf-8"))
        tmp = Path(tempfile.mkdtemp())
        try:
            docs = tmp / "docs"
            shutil.copytree(ROOT / "sample_docs", docs)
            files, _ = build_index(docs)
            self.assertEqual(files, 3)
            for c in cases:
                res = search(docs, c["question"], top=1)
                self.assertTrue(res, c["question"])
                self.assertEqual(res[0][1]["file"], c["expected_file"], c["question"])
        finally:
            shutil.rmtree(tmp)

    def test_non_utf8_file_is_reported(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "good.md").write_text("backup policy", encoding="utf-8")
            (tmp / "bad.txt").write_bytes(b"\xff\xfe\x00bad")
            skipped = []
            files, _ = build_index(tmp, skipped)
            self.assertEqual(files, 1)
            self.assertEqual(skipped, ["bad.txt"])
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
