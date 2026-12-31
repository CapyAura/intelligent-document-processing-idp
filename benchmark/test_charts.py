"""Offline tests for make_charts.py: helper functions on synthetic rows plus
real-CSV aggregates that the final-report figures rely on."""
import csv
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import make_charts as mc  # noqa: E402

RESULTS = Path(__file__).resolve().parent / "results"


def slot(label, conf=None, column="confidence"):
    row = {"label": label, "file": "x.pdf", "doc_type": "lease-agreement",
           "gt_page": "1", "route": "sync"}
    if conf is not None:
        row[column] = str(conf)
    else:
        row[column] = ""
    return row


def timing(file, route, latency, status="ok"):
    return {"file": file, "route": route, "status": status,
            "latency_seconds": str(latency), "doc_type": "lease-agreement"}


def read(name):
    with open(RESULTS / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


class HelperTests(unittest.TestCase):
    def test_slot_stats_counts(self):
        rows = [slot("correct", 99), slot("correct", 88), slot("wrong", 60), slot("blank")]
        stats = mc.slot_stats(rows)
        self.assertEqual(stats["total"], 4)
        self.assertEqual(stats["correct"], 2)
        self.assertEqual(stats["wrong"], 1)
        self.assertEqual(stats["blank"], 1)
        self.assertEqual(stats["answered"], 3)
        self.assertAlmostEqual(stats["accuracy"], 50.0)
        self.assertAlmostEqual(stats["coverage"], 75.0)
        self.assertAlmostEqual(stats["correct_answered"], 200.0 / 3)

    def test_slot_stats_no_answers(self):
        stats = mc.slot_stats([slot("blank"), slot("blank")])
        self.assertIsNone(stats["correct_answered"])
        self.assertAlmostEqual(stats["coverage"], 0.0)

    def test_confidence_stats_ignores_empty_and_counts_below(self):
        rows = [slot("correct", 95), slot("correct", 80), slot("wrong", 79.9), slot("blank")]
        stats = mc.confidence_stats(rows, "confidence")
        self.assertEqual(stats["n"], 3)
        self.assertEqual(stats["below"], 1)
        self.assertAlmostEqual(stats["below_rate"], 100.0 / 3)
        self.assertAlmostEqual(stats["min"], 79.9)
        self.assertAlmostEqual(stats["max"], 95.0)
        self.assertAlmostEqual(stats["median"], 80.0)

    def test_confidence_stats_empty(self):
        self.assertEqual(mc.confidence_stats([], "confidence")["n"], 0)

    def test_confidence_hist_edges(self):
        edges = mc.CONF_EDGES
        self.assertEqual(edges[0], 50)
        self.assertEqual(edges[-1], 100)
        hist = mc.confidence_hist([50, 54.9, 55, 79.99, 80, 99.99, 100, 45, 100.5])
        self.assertEqual(sum(hist), 9)
        self.assertEqual(len(hist), len(edges) - 1)
        # 50 and 54.9 -> bin 50-55; 55 -> 55-60; 79.99 -> 75-80; 80 -> 80-85;
        # 99.99 and 100 and 100.5 -> last bin 95-100; 45 -> first bin.
        self.assertEqual(hist[0], 3)
        self.assertEqual(hist[1], 1)
        self.assertEqual(hist[5], 1)
        self.assertEqual(hist[6], 1)
        self.assertEqual(hist[-1], 3)

    def test_confidence_hist_below_threshold(self):
        hist = mc.confidence_hist([51.0, 53.0, 79.0])
        below = sum(hist[:6])
        self.assertEqual(below, 3)

    def test_latency_stats(self):
        rows = [timing("a.pdf", "sync", 1.0), timing("b.pdf", "sync", 3.0),
                timing("c.pdf", "sync", 4.0), timing("d.pdf", "sync", 0.5, status="error")]
        stats = mc.latency_stats(rows)
        self.assertEqual(stats["n"], 3)
        self.assertAlmostEqual(stats["mean"], 8.0 / 3)
        self.assertAlmostEqual(stats["median"], 3.0)
        self.assertAlmostEqual(stats["min"], 1.0)
        self.assertAlmostEqual(stats["max"], 4.0)

    def test_async_per_file_only_async_ok(self):
        rows = [timing("a.pdf", "async", 2.0), timing("b.pdf", "sync", 9.0),
                timing("c.pdf", "async", 3.0, status="error")]
        self.assertEqual(mc.async_per_file(rows), {"a.pdf": 2.0})

    def test_file_format(self):
        self.assertEqual(mc.file_format({"file": "leave-application-01.JPG"}), "jpg")
        self.assertEqual(mc.file_format({"file": "sale-contract-01.pdf"}), "pdf")

    def test_group_stats_custom_value_fn(self):
        rows = [slot("correct", 99), slot("blank")]
        rows[0]["file"] = "a.pdf"
        rows[1]["file"] = "b.jpg"
        stats = mc.group_stats(rows, None, mc.file_format)
        self.assertEqual(stats["pdf"]["total"], 1)
        self.assertEqual(stats["jpg"]["total"], 1)
        self.assertEqual(stats["jpg"]["blank"], 1)


class RealDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q_slots = read("queries-slots.csv")
        cls.f_slots = read("forms-slots.csv")
        cls.q_time = read("queries-timing.csv")
        cls.f_time = read("forms-timing.csv")
        cls.data = mc.summary(cls.q_slots, cls.f_slots, cls.q_time, cls.f_time)

    def test_queries_overall(self):
        s = self.data["overall"]["Queries"]
        self.assertEqual(s["total"], 319)
        self.assertEqual(s["correct"], 307)
        self.assertEqual(s["wrong"], 6)
        self.assertEqual(s["blank"], 6)
        self.assertEqual(s["answered"], 313)
        self.assertAlmostEqual(s["accuracy"], 96.24, places=1)
        self.assertAlmostEqual(s["coverage"], 98.12, places=1)

    def test_forms_overall(self):
        s = self.data["overall"]["FORMS"]
        self.assertEqual(s["total"], 319)
        self.assertEqual(s["correct"], 319)
        self.assertEqual(s["wrong"], 0)
        self.assertEqual(s["blank"], 0)
        self.assertAlmostEqual(s["accuracy"], 100.0)
        self.assertAlmostEqual(s["coverage"], 100.0)

    def test_doc_type_slots(self):
        self.assertEqual(self.data["doc_types"][0], "lease-agreement")
        expected = {"lease-agreement": 55, "employment-contract": 54, "service-contract": 44,
                    "sale-contract": 42, "staff-id-replacement": 28, "leave-application": 27,
                    "payment-request": 24, "transfer-request": 24, "student-confirmation": 21}
        for name, total in expected.items():
            self.assertEqual(self.data["by_doc_type"]["Queries"][name]["total"], total)
            self.assertEqual(self.data["by_doc_type"]["FORMS"][name]["total"], total)
        q = self.data["by_doc_type"]["Queries"]
        self.assertEqual(q["lease-agreement"]["correct"], 53)
        self.assertEqual(q["employment-contract"]["correct"], 51)
        self.assertEqual(q["sale-contract"]["correct"], 41)
        self.assertEqual(q["payment-request"]["correct"], 21)
        self.assertEqual(q["transfer-request"]["correct"], 21)
        for name in self.data["doc_types"]:
            self.assertEqual(self.data["by_doc_type"]["FORMS"][name]["correct"],
                             self.data["by_doc_type"]["FORMS"][name]["total"])

    def test_format_and_page(self):
        self.assertEqual(self.data["by_format"]["Queries"]["pdf"]["total"], 249)
        self.assertEqual(self.data["by_format"]["Queries"]["jpg"]["total"], 70)
        self.assertEqual(self.data["by_format"]["Queries"]["pdf"]["correct"], 242)
        self.assertEqual(self.data["by_format"]["Queries"]["jpg"]["correct"], 65)
        self.assertEqual(self.data["by_format"]["Queries"]["jpg"]["blank"], 5)
        self.assertEqual(self.data["by_page"]["Queries"]["1"]["correct"], 259)
        self.assertEqual(self.data["by_page"]["Queries"]["2"]["correct"], 48)

    def test_queries_confidence(self):
        conf = self.data["confidence"]
        self.assertEqual(conf["correct"]["n"], 307)
        self.assertEqual(conf["wrong"]["n"], 6)
        self.assertAlmostEqual(conf["correct"]["mean"], 96.64, places=2)
        self.assertAlmostEqual(conf["wrong"]["mean"], 67.33, places=2)
        self.assertEqual(conf["correct"]["below"], 8)
        self.assertEqual(conf["wrong"]["below"], 5)

    def test_forms_confidence(self):
        conf = self.data["confidence"]["forms"]
        self.assertEqual(conf["n"], 319)
        self.assertAlmostEqual(conf["mean"], 94.81, places=2)
        self.assertAlmostEqual(conf["median"], 95.05, places=2)
        self.assertAlmostEqual(conf["min"], 80.00, places=2)
        self.assertAlmostEqual(conf["max"], 95.67, places=2)
        self.assertEqual(conf["below"], 0)

    def test_latency_by_route(self):
        lat = self.data["latency"]
        self.assertEqual(lat["sync"]["Queries"]["n"], 20)
        self.assertEqual(lat["async"]["Queries"]["n"], 10)
        self.assertEqual(lat["sync"]["FORMS"]["n"], 20)
        self.assertEqual(lat["async"]["FORMS"]["n"], 10)
        self.assertAlmostEqual(lat["sync"]["Queries"]["mean"], 2.69, delta=0.01)
        self.assertAlmostEqual(lat["async"]["Queries"]["mean"], 7.97, delta=0.01)
        self.assertAlmostEqual(lat["sync"]["FORMS"]["mean"], 2.77, delta=0.01)
        self.assertAlmostEqual(lat["async"]["FORMS"]["mean"], 5.81, delta=0.01)
        self.assertAlmostEqual(lat["async"]["Queries"]["max"], 22.31, delta=0.01)
        self.assertAlmostEqual(lat["async"]["FORMS"]["max"], 8.86, delta=0.01)

    def test_async_files(self):
        q = self.data["async_files"]
        f = self.data["async_files_forms"]
        self.assertEqual(len(q), 10)
        self.assertEqual(set(q), set(f))
        self.assertAlmostEqual(q["employment-contract-01.pdf"], 22.31, delta=0.01)
        self.assertAlmostEqual(f["employment-contract-01.pdf"], 8.86, delta=0.01)
        self.assertEqual(sum(1 for name in q if f[name] < q[name]), 7)
        self.assertEqual(sum(1 for name in q if f[name] > q[name]), 3)


if __name__ == "__main__":
    unittest.main()
