"""Kiem tra query_parser tren response Textract that SV2 luu o tuan 1 va vai ca tong hop.

Chay: python src/backend/test_query_parser.py
"""
import csv
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from query_parser import parse_queries  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SAVED = ROOT / "evidence" / "w1" / "sv2" / "textract-test-results"


def _clean(cell):
    return cell.strip().lstrip("'").strip()


def _saved_query(alias, text, page=1):
    return {"Id": f"q-{alias}-{page}", "BlockType": "QUERY", "Page": page, "Query": {"Text": text, "Alias": alias}}


def _saved_result(text, confidence, page=1, rid=None):
    return {"Id": rid or f"r-{page}", "BlockType": "QUERY_RESULT", "Page": page, "Text": text, "Confidence": confidence}


class SavedResponsesTest(unittest.TestCase):
    def test_three_saved_leave_applications_match_console_csv(self):
        for folder in ("leave-application-01", "leave-application-02", "leave-application-03"):
            with self.subTest(folder=folder):
                data = json.loads((SAVED / folder / "analyzeDocResponse.json").read_text(encoding="utf-8"))
                with (SAVED / folder / "queryAnswers.csv").open(encoding="utf-8", newline="") as fh:
                    rows = list(csv.reader(fh))[1:]
                expected = {}
                for row in rows:
                    expected[_clean(row[3])] = (_clean(row[2]), float(_clean(row[4])))
                self.assertTrue(expected)

                got = parse_queries(data["Blocks"], list(expected))

                for alias, (value, confidence) in expected.items():
                    self.assertEqual(got[alias]["value"], value, alias)
                    self.assertAlmostEqual(got[alias]["confidence"], confidence, places=4, msg=alias)


class SyntheticTest(unittest.TestCase):
    def test_api_format_relationships_to_words(self):
        blocks = [
            {
                "Id": "q1", "BlockType": "QUERY", "Page": 1,
                "Query": {"Text": "What is the applicant's full name?", "Alias": "full_name"},
                "Relationships": [{"Type": "ANSWER", "Ids": ["r1"]}],
            },
            {
                "Id": "r1", "BlockType": "QUERY_RESULT", "Page": 1, "Confidence": 98.7,
                "Relationships": [{"Type": "ANSWER", "Ids": ["w1", "w2"]}],
            },
            {"Id": "w1", "BlockType": "WORD", "Page": 1, "Text": "Robert"},
            {"Id": "w2", "BlockType": "WORD", "Page": 1, "Text": "Miller"},
        ]
        got = parse_queries(blocks, ["full_name"])
        self.assertEqual(got["full_name"], {"value": "Robert Miller", "confidence": 98.7})

    def test_missing_result_and_alias_gives_null_pair(self):
        blocks = [
            _saved_query("full_name", "name?"),
            _saved_query("reason", "why?"),
            _saved_result("Robert Miller", 95.0, rid="r1"),
        ]
        got = parse_queries(blocks, ["full_name", "reason", "phone_number"])
        self.assertEqual(got["full_name"], {"value": "Robert Miller", "confidence": 95.0})
        self.assertEqual(got["reason"], {"value": None, "confidence": None})
        self.assertEqual(got["phone_number"], {"value": None, "confidence": None})

    def test_empty_answer_text_is_not_found_but_zero_confidence_is_kept(self):
        blocks = [
            _saved_query("full_name", "name?"),
            _saved_query("reason", "why?"),
            {"Id": "r1", "BlockType": "QUERY_RESULT", "Page": 1, "Text": "   ", "Confidence": 90.0},
            {"Id": "r2", "BlockType": "QUERY_RESULT", "Page": 1, "Text": "family", "Confidence": 0},
        ]
        got = parse_queries(blocks, ["full_name", "reason"])
        self.assertEqual(got["full_name"], {"value": None, "confidence": None})
        self.assertEqual(got["reason"], {"value": "family", "confidence": 0.0})

    def test_repeated_alias_across_pages_picks_highest_confidence_then_first_page(self):
        blocks = [
            _saved_query("full_name", "name?", page=1),
            _saved_result("Page One Low", 80.0, page=1, rid="r1"),
            _saved_query("full_name", "name?", page=2),
            _saved_result("Page Two High", 95.0, page=2, rid="r2"),
            _saved_query("full_name", "name?", page=3),
            _saved_result("Page Three Tie", 95.0, page=3, rid="r3"),
            _saved_query("reason", "why?", page=1),
            _saved_result("Tie First", 90.0, page=1, rid="r4"),
            _saved_query("reason", "why?", page=2),
            _saved_result("Tie Second", 90.0, page=2, rid="r5"),
        ]
        got = parse_queries(blocks, ["full_name", "reason"])
        self.assertEqual(got["full_name"], {"value": "Page Two High", "confidence": 95.0})
        self.assertEqual(got["reason"], {"value": "Tie First", "confidence": 90.0})


if __name__ == "__main__":
    unittest.main()
