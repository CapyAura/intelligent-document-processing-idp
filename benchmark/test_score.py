"""Test offline cho queries_extract.py va score.py (khong goi AWS)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import score  # noqa: E402
from bench_plan import ROOT  # noqa: E402
from queries_extract import classify, confidence_stats, extract_queries, norm_alias  # noqa: E402

W2_RAW_DIR = ROOT / "evidence" / "w2" / "sv1" / "raw"
W2_LEAVE_RAW = W2_RAW_DIR / "85fb2b4f-b198-4ea2-883f-93debcfaae40.json"
W2_CONTRACT_RAW = W2_RAW_DIR / "7ec1508f-bb5e-47c5-a7c6-812c5cd76279.json"


def q(qid, alias, text="Q?", page=1, rel_ids=None, rel_type="ANSWER"):
    block = {"BlockType": "QUERY", "Id": qid, "Page": page, "Query": {"Text": text, "Alias": alias}}
    if rel_ids is not None:
        block["Relationships"] = [{"Type": rel_type, "Ids": rel_ids}]
    return block


def r(rid, text="ans", conf=95.0, page=1, rels=None):
    block = {"BlockType": "QUERY_RESULT", "Id": rid, "Page": page}
    if text is not None:
        block["Text"] = text
    if conf is not None:
        block["Confidence"] = conf
    if rels is not None:
        block["Relationships"] = rels
    return block


def word(wid, text):
    return {"BlockType": "WORD", "Id": wid, "Text": text}


class PairingTests(unittest.TestCase):
    def test_forward_pair_and_child_words_in_ids_order(self):
        blocks = [
            q("q1", "full_name", rel_ids=["r1"]),
            r("r1", text=None, conf=97.0, rels=[{"Type": "CHILD", "Ids": ["w2", "w1"]}]),
            word("w1", "Anderson"),
            word("w2", "Chloe"),
        ]
        answers, warnings, stats = extract_queries(blocks)
        self.assertEqual(answers["FULL_NAME"]["answer_raw"], "Chloe Anderson")
        self.assertEqual(answers["FULL_NAME"]["confidence"], 97.0)
        self.assertEqual(answers["FULL_NAME"]["result_block_id"], "r1")
        self.assertEqual(stats["pairs"], 1)
        self.assertEqual(warnings, [])

    def test_child_join_skips_query_result_child(self):
        blocks = [
            q("q1", "a", rel_ids=["r1"]),
            r("r1", text="fallback", conf=90.0, rels=[{"Type": "CHILD", "Ids": ["w1", "r2", "w2"]}]),
            word("w1", "one"),
            word("w2", "two"),
            r("r2", text="other", conf=10.0),
        ]
        answers, warnings, _ = extract_queries(blocks)
        self.assertEqual(answers["A"]["answer_raw"], "one two")
        self.assertEqual(answers["A"]["confidence"], 90.0)

    def test_own_text_fallback_when_no_children(self):
        blocks = [q("q1", "a", rel_ids=["r1"]), r("r1", text="  own text  ", conf=88.0)]
        answers, warnings, _ = extract_queries(blocks)
        self.assertEqual(answers["A"]["answer_normalized"], "own text")
        self.assertEqual(warnings, [])

    def test_reverse_pairing_result_points_to_query(self):
        blocks = [
            q("q1", "a", rel_ids=[]),
            r("r1", text="value", conf=93.0, rels=[{"Type": "ANSWER", "Ids": ["q1"]}]),
        ]
        answers, warnings, _ = extract_queries(blocks)
        self.assertEqual(answers["A"]["answer_raw"], "value")
        self.assertEqual(answers["A"]["confidence"], 93.0)
        self.assertEqual(warnings, [])

    def test_no_console_order_fallback(self):
        blocks = [q("q1", "a"), r("r1", text="value", conf=93.0)]
        answers, warnings, stats = extract_queries(blocks)
        rec = answers["A"]
        self.assertEqual(rec["answer_normalized"], "")
        self.assertIsNone(rec["confidence"])
        self.assertEqual(rec["result_block_id"], "")
        self.assertEqual(stats["pairs"], 0)
        self.assertEqual([w["kind"] for w in warnings], ["no_relationships_in_raw"])

    def test_empty_relationship_lists_are_present_but_unpaired(self):
        blocks = [q("q1", "a", rel_ids=[]), r("r1", text="value", conf=93.0)]
        answers, warnings, stats = extract_queries(blocks)
        self.assertEqual(answers["A"]["answer_normalized"], "")
        self.assertEqual(stats["pairs"], 0)
        self.assertEqual([w["kind"] for w in warnings], ["unpaired_query_result"])

    def test_whitespace_only_answer_is_blank_with_null_confidence(self):
        blocks = [q("q1", "a", rel_ids=["r1"]), r("r1", text="  \t ", conf=99.0)]
        answers, _, _ = extract_queries(blocks)
        self.assertEqual(answers["A"]["answer_normalized"], "")
        self.assertIsNone(answers["A"]["confidence"])

    def test_confidence_zero_is_kept(self):
        blocks = [q("q1", "a", rel_ids=["r1"]), r("r1", text="x", conf=0.0)]
        answers, _, _ = extract_queries(blocks)
        self.assertEqual(answers["A"]["confidence"], 0.0)
        self.assertEqual(classify(answers["A"]["answer_normalized"], "y", "exact_case"), "wrong")

    def test_multiple_results_same_alias_highest_conf_then_smallest_page(self):
        blocks = [
            q("q1", " a ", rel_ids=["r1"], page=2),
            q("q2", "A", rel_ids=["r2"], page=1),
            q("q3", "a", rel_ids=["r3"], page=3),
            r("r1", text="low", conf=50.0, page=2),
            r("r2", text="tie", conf=90.0, page=1),
            r("r3", text="tie2", conf=90.0, page=3),
        ]
        answers, warnings, _ = extract_queries(blocks)
        self.assertEqual(list(answers), ["A"])
        self.assertEqual(answers["A"]["answer_raw"], "tie")
        self.assertEqual(warnings, [])

    def test_duplicate_result_reference_second_query_blank(self):
        blocks = [
            q("q1", "a", rel_ids=["r1"]),
            q("q2", "b", rel_ids=["r1"]),
            r("r1", text="v", conf=80.0),
        ]
        answers, warnings, _ = extract_queries(blocks)
        self.assertEqual(answers["A"]["answer_raw"], "v")
        self.assertEqual(answers["B"]["answer_normalized"], "")
        self.assertIsNone(answers["B"]["confidence"])
        self.assertEqual([w["kind"] for w in warnings], ["duplicate_result_reference"])

    def test_missing_query_block_and_unexpected_alias_warnings(self):
        blocks = [q("q1", "a", rel_ids=["r1"]), r("r1", text="v", conf=80.0), q("q2", "z", rel_ids=[])]
        answers, warnings, _ = extract_queries(blocks, expected_aliases={"A", "B"})
        kinds = sorted(w["kind"] for w in warnings)
        self.assertEqual(kinds, ["missing_query_block", "unexpected_alias"])
        self.assertEqual(sorted(answers), ["A", "Z"])

    def test_alias_normalization(self):
        self.assertEqual(norm_alias("  Full   Name "), "FULL NAME")


class ClassifyTests(unittest.TestCase):
    def test_blank(self):
        self.assertEqual(classify("", "x", "exact_case"), "blank")
        self.assertEqual(classify("   ", "x", "casefold"), "blank")

    def test_exact_case_vs_casefold(self):
        self.assertEqual(classify("ABC", "abc", "exact_case"), "wrong")
        self.assertEqual(classify("ABC", "abc", "casefold"), "correct")
        self.assertEqual(classify("ABC", "ABC", "exact_case"), "correct")

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            classify("a", "a", "fuzzy")


class ConfidenceStatsTests(unittest.TestCase):
    def test_empty(self):
        cs = confidence_stats([])
        self.assertEqual(cs["n"], 0)
        self.assertIsNone(cs["mean_correct"])
        self.assertIsNone(cs["mean_wrong"])
        self.assertEqual(cs["false_high_den"], 0)

    def test_rates(self):
        rows = [
            {"label": "correct", "confidence": 90.0},
            {"label": "correct", "confidence": 70.0},
            {"label": "wrong", "confidence": 85.0},
            {"label": "wrong", "confidence": 40.0},
            {"label": "blank", "confidence": None},
        ]
        cs = confidence_stats(rows, 80)
        self.assertEqual(cs["n"], 4)
        self.assertEqual((cs["false_high_num"], cs["false_high_den"]), (1, 2))
        self.assertEqual((cs["missed_low_num"], cs["missed_low_den"]), (1, 2))
        self.assertEqual(cs["mean_correct"], 80.0)
        self.assertEqual(cs["mean_wrong"], 62.5)
        self.assertEqual(cs["min_all"], 40.0)
        self.assertEqual(cs["max_all"], 90.0)


class Week2RawTests(unittest.TestCase):
    def _run(self, path, expected):
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        blocks = doc.get("Blocks", [])
        return extract_queries(blocks, expected_aliases=expected)

    def test_leave_application_02(self):
        expected = {
            "FULL_NAME", "DATE_OF_BIRTH", "DEPARTMENT", "POSITION", "PHONE_NUMBER",
            "LEAVE_START_DATE", "NUMBER_OF_LEAVE_DAYS", "REASON", "APPLICATION_DATE",
        }
        answers, warnings, stats = self._run(W2_LEAVE_RAW, expected)
        self.assertEqual(len(answers), 9)
        self.assertEqual(warnings, [])
        self.assertEqual(stats["unpaired_results"], 0)
        self.assertEqual(answers["NUMBER_OF_LEAVE_DAYS"]["answer_raw"], "2 days")
        self.assertAlmostEqual(answers["NUMBER_OF_LEAVE_DAYS"]["confidence"], 71.0)

    def test_employment_contract_01(self):
        with open(W2_CONTRACT_RAW, encoding="utf-8") as fh:
            blocks = json.load(fh)["Blocks"]
        answers, warnings, stats = extract_queries(blocks)
        self.assertEqual(len(answers), 18)
        self.assertEqual(stats["unpaired_results"], 0)
        self.assertEqual(warnings, [])
        blanks = [a for a, rec in answers.items() if not rec["answer_normalized"]]
        self.assertEqual(
            sorted(blanks),
            ["JOB_TITLE", "MONTHLY_SALARY", "PROBATION_PERIOD", "SALARY_PAYMENT_DATE", "WORKPLACE"],
        )
        for a in blanks:
            self.assertIsNone(answers[a]["confidence"])


class Week2PartialScoreTests(unittest.TestCase):
    def test_partial_score_two_week2_raws(self):
        raw_map = {
            W2_LEAVE_RAW.name: "leave-application-02.pdf",
            W2_CONTRACT_RAW.name: "employment-contract-01.pdf",
        }
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            map_path = tmp_path / "raw-map.json"
            map_path.write_text(json.dumps(raw_map), encoding="utf-8")
            out_dir = tmp_path / "out"
            code = score.main(
                ["--raw-dir", str(W2_RAW_DIR), "--out-dir", str(out_dir),
                 "--raw-map", str(map_path), "--allow-partial"]
            )
            self.assertEqual(code, 0)
            rows = score.read_csv_rows(out_dir / "queries-slots.csv")
            by_file = {}
            for row in rows:
                by_file.setdefault(row["file"], []).append(row)
            self.assertEqual(len(by_file["leave-application-02.pdf"]), 9)
            self.assertEqual(sum(r["label"] == "correct" for r in by_file["leave-application-02.pdf"]), 9)
            contract = by_file["employment-contract-01.pdf"]
            self.assertEqual(len(contract), 18)
            labels = {"correct": 0, "wrong": 0, "blank": 0}
            for row in contract:
                labels[row["label"]] += 1
            self.assertEqual(labels, {"correct": 11, "wrong": 2, "blank": 5})
            wrong_aliases = sorted(r["alias"] for r in contract if r["label"] == "wrong")
            self.assertEqual(wrong_aliases, ["contract_type", "start_date"])
            for row in contract:
                if row["label"] == "blank":
                    self.assertEqual(row["confidence"], "")
            summary = (out_dir / "queries-summary.md").read_text(encoding="utf-8")
            self.assertIn("BẢN KIỂM THỬ MỘT PHẦN, KHÔNG PHẢI KẾT QUẢ BENCHMARK", summary)
            self.assertIn("320 slot cấu hình, 1 excluded, 319 chấm được", summary)


if __name__ == "__main__":
    unittest.main(verbosity=2)
