"""Test offline cho forms_extract.py, forms_score.py, run_forms.py (khong goi AWS)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

import forms_extract as fe  # noqa: E402
import run_forms  # noqa: E402
import run_queries  # noqa: E402
import score  # noqa: E402
from bench_plan import ROOT, build_plan_checked  # noqa: E402


def kv(kid, vid, key_text, value_text, top, page=1, kconf=95.0, vconf=90.0, left=0.1):
    """Tao cap KEY/VALUE don gian: KEY CHILD mot WORD, VALUE CHILD mot WORD."""
    kw, vw = f"{kid}-w", f"{vid}-w"
    key_block = {
        "BlockType": "KEY_VALUE_SET",
        "Id": kid,
        "EntityTypes": ["KEY"],
        "Page": page,
        "Geometry": {"BoundingBox": {"Top": top, "Left": left}},
        "Relationships": [
            {"Type": "CHILD", "Ids": [kw]},
            {"Type": "VALUE", "Ids": [vid]},
        ],
    }
    if kconf is not None:
        key_block["Confidence"] = kconf
    value_block = {
        "BlockType": "KEY_VALUE_SET",
        "Id": vid,
        "EntityTypes": ["VALUE"],
        "Page": page,
        "Geometry": {"BoundingBox": {"Top": top, "Left": 0.5}},
        "Relationships": [{"Type": "CHILD", "Ids": [vw]}],
    }
    if vconf is not None:
        value_block["Confidence"] = vconf
    blocks = [
        key_block,
        {"BlockType": "WORD", "Id": kw, "Text": key_text, "Confidence": 99.0, "Page": page},
        value_block,
        {"BlockType": "WORD", "Id": vw, "Text": value_text, "Confidence": 98.0, "Page": page},
    ]
    return blocks


def key_only(kid, key_text, top, page=1, kconf=95.0):
    kw = f"{kid}-w"
    block = {
        "BlockType": "KEY_VALUE_SET",
        "Id": kid,
        "EntityTypes": ["KEY"],
        "Page": page,
        "Geometry": {"BoundingBox": {"Top": top, "Left": 0.1}},
        "Relationships": [{"Type": "CHILD", "Ids": [kw]}],
    }
    if kconf is not None:
        block["Confidence"] = kconf
    return [block, {"BlockType": "WORD", "Id": kw, "Text": key_text, "Confidence": 99.0, "Page": page}]


def value_only(vid, value_text, top, page=1, vconf=90.0):
    vw = f"{vid}-w"
    block = {
        "BlockType": "KEY_VALUE_SET",
        "Id": vid,
        "EntityTypes": ["VALUE"],
        "Page": page,
        "Geometry": {"BoundingBox": {"Top": top, "Left": 0.5}},
        "Relationships": [{"Type": "CHILD", "Ids": [vw]}],
    }
    if vconf is not None:
        block["Confidence"] = vconf
    return [block, {"BlockType": "WORD", "Id": vw, "Text": value_text, "Confidence": 98.0, "Page": page}]


LEAVE_GT = [
    ("Full name:", "full_name", "Robert Miller", 0.10),
    ("Date of birth:", "date_of_birth", "11/26/2000", 0.15),
    ("Department:", "department", "Sales Department", 0.20),
    ("Position:", "position", "Team Leader", 0.25),
    ("Phone number:", "phone_number", "0946 865 209", 0.30),
    ("Leave start date:", "leave_start_date", "07/19/2026", 0.35),
    ("Number of leave days:", "number_of_leave_days", "2 days", 0.40),
    ("Reason:", "reason", "Scheduled medical appointment", 0.45),
    ("Application date:", "application_date", "01/12/2026", 0.50),
]


def leave_blocks(omit=(), wrong=None, conf_override=None):
    """Raw FORMS cho leave-application-01.jpg; omit: field bo qua; wrong: {field: value_sai}."""
    wrong = wrong or {}
    conf_override = conf_override or {}
    blocks = []
    for i, (label, field, value, top) in enumerate(LEAVE_GT):
        if field in omit:
            continue
        vconf = conf_override.get(field, 90.0 - i)
        kconf = 95.0 - i * 0.5
        if vconf is None:
            blocks += kv(f"k{i}", f"v{i}", label, wrong.get(field, value), top, kconf=kconf, vconf=None)
        else:
            blocks += kv(f"k{i}", f"v{i}", label, wrong.get(field, value), top, kconf=kconf, vconf=vconf)
    return blocks


def write_raw(path, blocks, file_name="leave-application-01.jpg", **meta_extra):
    meta = {
        "feature": "FORMS",
        "file": file_name,
        "label": "bench",
        "route": "sync",
        "pages": 1,
        "region": "us-east-1",
        "status": "ok",
        "latency_seconds": 1.5,
        "started_at": "2026-12-31T06:00:00.000Z",
        "finished_at": "2026-12-31T06:00:01.500Z",
    }
    meta.update(meta_extra)
    doc = {"metadata": meta, "response": {"Blocks": blocks}}
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


class NormalizeTests(unittest.TestCase):
    def test_key_normalize_and_value_normalize(self):
        self.assertEqual(fe.normalize_key("  Company   name :  "), "company name")
        self.assertEqual(fe.normalize_key("Reason::"), "reason")
        # NFKC: full-width colon va chu full-width
        self.assertEqual(fe.normalize_key("Ｐｈｏｎｅ："), "phone")
        self.assertEqual(fe.normalize_key("Phone:"), "phone")
        # value khong bo ':' va giu nguyen chu hoa/thuong o buoc normalize_value
        self.assertEqual(fe.normalize_value("  Paid:  Cash  "), "Paid: Cash")


class KeyMapTests(unittest.TestCase):
    def test_real_key_map_has_50_keys(self):
        key_map = fe.load_key_map()
        self.assertEqual(len(key_map), 50)
        self.assertEqual(key_map["company name"]["field"], "company_name")
        self.assertEqual(len({v["field"] for v in key_map.values()}), 50)

    def test_bad_key_map_raises(self):
        header = "label_raw,key_normalized,field\n"
        body = "\n".join(f"Label {i}:,label {i},company_name" for i in range(50))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "map.csv"
            p.write_text(header + body + "\n", encoding="utf-8")
            with self.assertRaises(fe.KeyMapError):
                fe.load_key_map(p)

    def test_bad_normalization_raises(self):
        lines = ["label_raw,key_normalized,field"]
        fields = sorted(fe.COMPARISON_MODE)
        for i, field in enumerate(fields):
            norm = f"label {i}"
            if i == 0:
                norm = "Label 0"  # chua chuan hoa
            lines.append(f"Label {i}:,{norm},{field}")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "map.csv"
            p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            with self.assertRaises(fe.KeyMapError) as ctx:
                fe.load_key_map(p)
            self.assertIn("chua chuan hoa", str(ctx.exception))


class ExtractTests(unittest.TestCase):
    def test_key_words_joined_in_child_ids_order(self):
        blocks = [
            {
                "BlockType": "KEY_VALUE_SET",
                "Id": "k1",
                "EntityTypes": ["KEY"],
                "Page": 1,
                "Confidence": 91.0,
                "Relationships": [
                    {"Type": "CHILD", "Ids": ["w2", "w1"]},
                    {"Type": "VALUE", "Ids": ["v1"]},
                ],
            },
            {"BlockType": "WORD", "Id": "w1", "Text": "name:", "Confidence": 99.0},
            {"BlockType": "WORD", "Id": "w2", "Text": "Full", "Confidence": 98.0},
            {
                "BlockType": "KEY_VALUE_SET",
                "Id": "v1",
                "EntityTypes": ["VALUE"],
                "Page": 1,
                "Confidence": 87.0,
                "Relationships": [{"Type": "CHILD", "Ids": ["w4", "w3"]}],
            },
            {"BlockType": "WORD", "Id": "w3", "Text": "Miller", "Confidence": 97.0},
            {"BlockType": "WORD", "Id": "w4", "Text": "Robert", "Confidence": 96.0},
        ]
        pairs, kwv, vwk, warnings, stats = fe.extract_key_values(blocks, "f.pdf")
        self.assertEqual(len(pairs), 1)
        p = pairs[0]
        self.assertEqual(p["key_raw"], "Full name:")
        self.assertEqual(p["key_normalized"], "full name")
        self.assertEqual(p["key_confidence"], 91.0)
        self.assertEqual(p["value_raw"], "Robert Miller")
        self.assertEqual(p["value_normalized"], "Robert Miller")
        self.assertEqual(p["value_confidence"], 87.0)
        self.assertEqual(p["block_id"], "k1")
        self.assertEqual(p["value_block_id"], "v1")
        self.assertEqual(kwv, [])
        self.assertEqual(vwk, [])
        self.assertEqual(warnings, [])

    def test_pairing_by_value_relationship_not_geometry(self):
        # KEY o tren, VALUE o duoi cung trang nhung KEY tro sang VALUE khac.
        b1 = kv("k1", "v1", "Full name:", "First", 0.1)
        b2 = kv("k2", "v2", "Phone:", "111", 0.5)
        # Doi duong: k1 tro toi v2, k2 tro toi v1
        b1[0]["Relationships"][1]["Ids"] = ["v2"]
        b2[0]["Relationships"][1]["Ids"] = ["v1"]
        pairs, _, _, warnings, _ = fe.extract_key_values(b1 + b2)
        got = {p["key_raw"]: p["value_raw"] for p in pairs}
        self.assertEqual(got, {"Full name:": "111", "Phone:": "First"})
        self.assertEqual(warnings, [])

    def test_key_without_value_and_value_without_key(self):
        blocks = kv("k1", "v1", "Full name:", "Robert Miller", 0.1)
        blocks += key_only("k2", "Reason:", 0.2)
        blocks += value_only("v3", "orphan", 0.3)
        pairs, kwv, vwk, warnings, stats = fe.extract_key_values(blocks, "f.pdf")
        self.assertEqual(len(pairs), 1)
        self.assertEqual([r["block_id"] for r in kwv], ["k2"])
        self.assertEqual(kwv[0]["key_raw"], "Reason:")
        self.assertEqual([r["block_id"] for r in vwk], ["v3"])
        self.assertEqual(vwk[0]["value_raw"], "orphan")
        self.assertEqual(stats["key_blocks"], 2)
        self.assertEqual(stats["value_blocks"], 2)

    def test_duplicate_value_reference_second_key_goes_structural(self):
        blocks = kv("k1", "v1", "Full name:", "Robert Miller", 0.1)
        blocks += kv("k2", "v2", "Phone:", "1", 0.2)
        blocks[4]["Relationships"][1]["Ids"] = ["v1"]  # k2 cung tro toi v1
        pairs, kwv, _, warnings, _ = fe.extract_key_values(blocks, "f.pdf")
        self.assertEqual(len(pairs), 1)
        self.assertEqual([r["block_id"] for r in kwv], ["k2"])
        self.assertIn("duplicate_value_reference", [w["kind"] for w in warnings])

    def test_dangling_value_relationship(self):
        blocks = kv("k1", "v1", "Full name:", "Robert Miller", 0.1)
        blocks[0]["Relationships"][1]["Ids"] = ["missing"]
        pairs, kwv, _, warnings, _ = fe.extract_key_values(blocks, "f.pdf")
        self.assertEqual(pairs, [])
        self.assertEqual(len(kwv), 1)
        self.assertIn("dangling_relationship", [w["kind"] for w in warnings])


class ConfidenceSchemaTests(unittest.TestCase):
    def test_ok_schema_with_word_confidence_missing_is_info_only(self):
        blocks = kv("k1", "v1", "Full name:", "Robert Miller", 0.1, kconf=95.0, vconf=90.0)
        for b in blocks:
            if b["BlockType"] == "WORD":
                b.pop("Confidence", None)
        res = fe.check_confidence_schema(blocks, "f.pdf", "raw/f.json")
        self.assertTrue(res["schema_ok"])
        self.assertEqual(res["kinds"]["KEY"]["ok"], 1)
        self.assertEqual(res["kinds"]["VALUE"]["ok"], 1)
        self.assertEqual(res["kinds"]["WORD"]["missing"], 2)
        self.assertTrue(all(v["severity"] == "info" for v in res["violations"]))

    def test_missing_value_confidence_is_hard_failure(self):
        blocks = kv("k1", "v1", "Full name:", "Robert Miller", 0.1, kconf=95.0, vconf=None)
        res = fe.check_confidence_schema(blocks, "f.pdf", "raw/f.json")
        self.assertFalse(res["schema_ok"])
        self.assertEqual(res["kinds"]["VALUE"]["missing"], 1)
        hard = [v for v in res["violations"] if v["severity"] == "hard"]
        self.assertEqual(len(hard), 1)
        self.assertEqual(hard[0]["block_kind"], "VALUE")
        self.assertEqual(hard[0]["confidence_present"], "no")
        self.assertEqual(hard[0]["status"], "missing")

    def test_out_of_range_and_string_are_not_ok(self):
        b1 = kv("k1", "v1", "A:", "1", 0.1, kconf=150.0, vconf="high")
        res = fe.check_confidence_schema(b1, "f.pdf", "")
        self.assertFalse(res["schema_ok"])
        self.assertEqual(res["kinds"]["KEY"]["out_of_range"], 1)
        self.assertEqual(res["kinds"]["VALUE"]["not_numeric"], 1)

    def test_zero_and_hundred_are_valid(self):
        res = fe.check_confidence_schema(kv("k1", "v1", "A:", "1", 0.1, kconf=0, vconf=100.0), "f.pdf", "")
        self.assertTrue(res["schema_ok"])
        self.assertEqual(res["kinds"]["KEY"]["min"], 0.0)
        self.assertEqual(res["kinds"]["VALUE"]["max"], 100.0)

    def test_combine_schema_requires_key_and_value(self):
        ok = fe.check_confidence_schema(kv("k1", "v1", "A:", "1", 0.1), "a.pdf", "")
        bad = fe.check_confidence_schema(kv("k2", "v2", "B:", "2", 0.1, vconf=None), "b.pdf", "")
        combined = fe.combine_schema([ok, ok])
        self.assertTrue(combined["schema_ok"])
        self.assertEqual(combined["total_key"], 2)
        combined_bad = fe.combine_schema([ok, bad])
        self.assertFalse(combined_bad["schema_ok"])
        self.assertEqual(len(combined_bad["violations"]), 1)
        self.assertFalse(fe.combine_schema([])["schema_ok"])


class FirstFiveTests(unittest.TestCase):
    def test_first_five_only_checks_first_n(self):
        key_map = fe.load_key_map()
        pairs = [
            {"block_id": "k1", "page": 1, "key_top": 0.1, "key_left": 0.1, "key_raw": "Full name:", "key_normalized": "full name"},
            {"block_id": "k2", "page": 1, "key_top": 0.2, "key_left": 0.1, "key_raw": "Phone:", "key_normalized": "phone"},
            {"block_id": "k3", "page": 1, "key_top": 0.3, "key_left": 0.1, "key_raw": "Unknown x:", "key_normalized": "unknown x"},
            {"block_id": "k4", "page": 1, "key_top": 0.4, "key_left": 0.1, "key_raw": "Reason:", "key_normalized": "reason"},
            {"block_id": "k5", "page": 1, "key_top": 0.5, "key_left": 0.1, "key_raw": "Department:", "key_normalized": "department"},
            {"block_id": "k6", "page": 1, "key_top": 0.6, "key_left": 0.1, "key_raw": "Unknown y:", "key_normalized": "unknown y"},
        ]
        rows = fe.first_five_check(pairs, key_map, "f.pdf")
        self.assertEqual(len(rows), 5)
        self.assertEqual([r["status"] for r in rows], ["ok", "ok", "mismatch", "ok", "ok"])
        self.assertEqual(rows[0]["matched_field"], "full_name")
        self.assertEqual(rows[2]["matched_field"], "")


class MapAndMatchTests(unittest.TestCase):
    def _pair(self, key, value, bid="k1", top=0.1, page=1):
        return {
            "file": "f.pdf",
            "doc_type": "leave-application",
            "block_id": bid,
            "value_block_id": bid + "v",
            "page": page,
            "key_top": top,
            "key_left": 0.1,
            "key_raw": key,
            "key_normalized": fe.normalize_key(key),
            "value_raw": value,
            "value_normalized": fe.normalize_value(value),
            "key_confidence": 90.0,
            "value_confidence": 80.0,
        }

    def test_unmapped_and_field_not_in_doc_type(self):
        key_map = fe.load_key_map()
        pairs = [
            self._pair("Full name:", "Robert Miller"),
            self._pair("Tax ID:", "123", bid="k2"),
            self._pair("Banana:", "x", bid="k3"),
        ]
        mapped, unmapped = fe.map_pairs_to_fields(pairs, key_map, {"full_name"})
        self.assertEqual(len(mapped), 1)
        self.assertEqual(mapped[0]["field"], "full_name")
        reasons = {r["key_normalized"]: r["reason"] for r in unmapped}
        self.assertEqual(reasons, {"tax id": "field_not_in_doc_type", "banana": "key_not_in_map"})
        tax = [r for r in unmapped if r["key_normalized"] == "tax id"][0]
        self.assertEqual(tax["mapped_field"], "tax_id")
        self.assertEqual(tax["doc_type"], "leave-application")

    def _slot(self, field, occ, gt, mode="casefold"):
        return {
            "file": "f.pdf",
            "doc_type": "service-contract",
            "alias": field,
            "occurrence_index": str(occ),
            "field": field,
            "page": "1",
            "gt_raw": gt,
            "gt_normalized": gt,
            "comparison_mode": mode,
            "scorable": "yes",
            "note": "",
        }

    def test_exact_first_then_order_and_extras(self):
        slots = [self._slot("reason", 1, "A"), self._slot("reason", 2, "B")]
        pairs = [
            {**self._pair("Reason:", "B", bid="k1", top=0.1), "field": "reason"},
            {**self._pair("Reason:", "A", bid="k2", top=0.2), "field": "reason"},
            {**self._pair("Reason:", "C", bid="k3", top=0.3), "field": "reason"},
        ]
        matched, extras = fe.match_file_pairs(slots, pairs)
        self.assertEqual(matched[("reason", 1)][0]["block_id"], "k2")
        self.assertEqual(matched[("reason", 1)][1], "exact")
        self.assertEqual(matched[("reason", 2)][0]["block_id"], "k1")
        self.assertEqual(matched[("reason", 2)][1], "exact")
        self.assertEqual([e["block_id"] for e in extras], ["k3"])

    def test_order_fallback_uses_reading_order_and_occ_index(self):
        slots = [self._slot("company_name", 1, "X1"), self._slot("company_name", 2, "X2")]
        pairs = [
            {**self._pair("Company name:", "Y1", bid="kA", top=0.3), "field": "company_name"},
            {**self._pair("Company name:", "Y2", bid="kB", top=0.1), "field": "company_name"},
        ]
        matched, extras = fe.match_file_pairs(slots, pairs)
        self.assertEqual(matched[("company_name", 1)][0]["block_id"], "kB")
        self.assertEqual(matched[("company_name", 1)][1], "order")
        self.assertEqual(matched[("company_name", 2)][0]["block_id"], "kA")
        self.assertEqual(extras, [])

    def test_identical_gt_values_one_pair_leaves_other_slot_unmatched(self):
        slots = [self._slot("company_name", 1, "DONG DUONG LOGISTICS JOINT STOCK COMPANY"),
                 self._slot("company_name", 2, "DONG DUONG LOGISTICS JOINT STOCK COMPANY")]
        pairs = [{**self._pair("Company name:", "DONG DUONG LOGISTICS JOINT STOCK COMPANY", bid="k1"),
                  "field": "company_name"}]
        matched, extras = fe.match_file_pairs(slots, pairs)
        self.assertIn(("company_name", 1), matched)
        self.assertEqual(matched[("company_name", 1)][1], "exact")
        self.assertNotIn(("company_name", 2), matched)
        self.assertEqual(extras, [])

    def test_identical_gt_values_two_pairs_both_exact(self):
        slots = [self._slot("company_name", 1, "ACME"), self._slot("company_name", 2, "ACME")]
        pairs = [
            {**self._pair("Company name:", "ACME", bid="k1", top=0.1), "field": "company_name"},
            {**self._pair("Company name:", "ACME", bid="k2", top=0.2), "field": "company_name"},
        ]
        matched, extras = fe.match_file_pairs(slots, pairs)
        self.assertEqual(matched[("company_name", 1)][0]["block_id"], "k1")
        self.assertEqual(matched[("company_name", 2)][0]["block_id"], "k2")
        self.assertEqual(matched[("company_name", 2)][1], "exact")
        self.assertEqual(extras, [])

    def test_exact_case_mode(self):
        slots = [self._slot("full_name", 1, "Robert Miller", mode="exact_case")]
        lower = [{**self._pair("Full name:", "robert miller"), "field": "full_name"}]
        matched, _ = fe.match_file_pairs(slots, lower)
        self.assertEqual(matched[("full_name", 1)][1], "order")
        exact = [{**self._pair("Full name:", "Robert Miller"), "field": "full_name"}]
        matched, _ = fe.match_file_pairs(slots, exact)
        self.assertEqual(matched[("full_name", 1)][1], "exact")


class FormsScoreEndToEndTests(unittest.TestCase):
    def _run(self, blocks, extra_args=None, file_name="leave-application-01.jpg", **meta):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        raw_dir = root / "raw"
        raw_dir.mkdir()
        write_raw(raw_dir / "raw1.json", blocks, file_name=file_name, **meta)
        out_dir = root / "out"
        pairs_out = root / "forms-pairs.csv"
        argv = [
            "--feature", "forms",
            "--raw-dir", str(raw_dir),
            "--out-dir", str(out_dir),
            "--pairs-out", str(pairs_out),
            "--allow-partial",
        ] + list(extra_args or [])
        code = score.main(argv)
        return code, out_dir, pairs_out

    def _full_blocks(self):
        blocks = leave_blocks(omit=("application_date",), wrong={"phone_number": "000 wrong"})
        blocks += kv("k20", "v20", "Reason:", "Other", 0.60, kconf=90.0, vconf=85.0)
        blocks += kv("k21", "v21", "Extra field:", "x", 0.65, kconf=90.0, vconf=85.0)
        blocks += kv("k22", "v22", "Tax ID:", "123", 0.70, kconf=90.0, vconf=85.0)
        blocks += key_only("k23", "Dangling key:", 0.75)
        blocks += value_only("v24", "orphan", 0.80)
        return blocks

    def test_e2e_slots_pairs_unmapped_extras_structural(self):
        code, out_dir, pairs_out = self._run(self._full_blocks())
        self.assertEqual(code, 0)
        rows = score.read_csv_rows(out_dir / "forms-slots.csv")
        self.assertEqual(len(rows), 9)
        labels = {"correct": 0, "wrong": 0, "blank": 0}
        by_field = {}
        for r in rows:
            labels[r["label"]] += 1
            by_field[r["field"]] = r
        self.assertEqual(labels, {"correct": 7, "wrong": 1, "blank": 1})
        self.assertEqual(by_field["phone_number"]["label"], "wrong")
        self.assertEqual(by_field["phone_number"]["pair_source"], "order")
        self.assertEqual(by_field["application_date"]["label"], "blank")
        self.assertEqual(by_field["application_date"]["answer_raw"], "")
        self.assertEqual(by_field["application_date"]["pair_confidence"], "")
        fn = by_field["full_name"]
        self.assertEqual(fn["label"], "correct")
        self.assertEqual(fn["pair_source"], "exact")
        self.assertEqual(fn["key_raw"], "Full name:")
        self.assertEqual(fn["key_normalized"], "full name")
        self.assertEqual(fn["answer_normalized"], "Robert Miller")
        self.assertEqual(float(fn["key_confidence"]), 95.0)
        self.assertEqual(float(fn["value_confidence"]), 90.0)
        self.assertEqual(float(fn["pair_confidence"]), 90.0)
        self.assertEqual(fn["route"], "sync")
        self.assertEqual(float(fn["latency_seconds"]), 1.5)
        self.assertEqual(fn["key_block_id"], "k0")
        self.assertEqual(fn["value_block_id"], "v0")

        pairs = score.read_csv_rows(pairs_out)
        self.assertEqual(
            list(pairs[0].keys()),
            ["file", "doc_type", "field", "occurrence_index", "page", "key_raw", "key_normalized",
             "value_raw", "value_normalized", "key_confidence", "value_confidence", "block_id", "pair_source"],
        )
        self.assertEqual(len(pairs), 8)
        self.assertEqual(sum(1 for p in pairs if p["pair_source"] == "order"), 1)
        reason_pair = [p for p in pairs if p["field"] == "reason"][0]
        self.assertEqual(reason_pair["value_raw"], "Scheduled medical appointment")
        self.assertEqual(reason_pair["occurrence_index"], "1")

        unmapped = score.read_csv_rows(out_dir / "forms-unmapped-keys.csv")
        reasons = {r["key_normalized"]: r["reason"] for r in unmapped}
        self.assertEqual(reasons, {"extra field": "key_not_in_map", "tax id": "field_not_in_doc_type"})

        extras = score.read_csv_rows(out_dir / "forms-extra-pairs.csv")
        self.assertEqual(len(extras), 1)
        self.assertEqual(extras[0]["value_raw"], "Other")

        structural = score.read_csv_rows(out_dir / "forms-structural-errors.csv")
        kinds = {r["kind"]: r["text"] for r in structural}
        self.assertEqual(kinds, {"key_without_value": "Dangling key:", "value_without_key": "orphan"})

        excluded = score.read_csv_rows(out_dir / "forms-excluded.csv")
        self.assertEqual(excluded, [])

        first5 = score.read_csv_rows(out_dir / "forms-first5-check.csv")
        self.assertEqual(len(first5), 5)
        self.assertTrue(all(r["status"] == "ok" for r in first5))

        schema = score.read_csv_rows(out_dir / "forms-confidence-schema.csv")
        kinds_seen = {(r["kind"], r["schema_ok"]) for r in schema}
        self.assertEqual(kinds_seen, {("KEY", "yes"), ("VALUE", "yes"), ("WORD", "yes")})
        self.assertEqual(score.read_csv_rows(out_dir / "forms-confidence-evidence.csv"), [])

        summary = (out_dir / "forms-summary.md").read_text(encoding="utf-8")
        self.assertIn("320 slot cấu hình, 1 excluded, 319 chấm được", summary)
        self.assertIn("BẢN KIỂM THỬ MỘT PHẦN, KHÔNG PHẢI KẾT QUẢ BENCHMARK", summary)
        self.assertIn("So sánh Queries và FORMS", summary)
        self.assertIn("Sync, 1 trang (FORMS)", summary)
        self.assertIn("Async, nhiều trang (FORMS)", summary)
        self.assertIn("Đúng 7, Sai 1, Trống 1 trên 9 slot chấm được", summary)
        self.assertIn("Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp", summary)
        self.assertIn("không phải đường đi hiện tại của ứng dụng với PDF", summary)
        self.assertIn("Cặp ghép theo thứ tự (pair_source = order)", summary)

    def test_e2e_missing_value_confidence_stops_confidence_step(self):
        blocks = leave_blocks(conf_override={"full_name": None})
        code, out_dir, _ = self._run(blocks)
        self.assertEqual(code, 0)
        rows = score.read_csv_rows(out_dir / "forms-slots.csv")
        by_field = {r["field"]: r for r in rows}
        self.assertEqual(by_field["full_name"]["label"], "correct")
        for col in ("key_confidence", "value_confidence", "pair_confidence"):
            self.assertEqual(by_field["full_name"][col], "")
            self.assertEqual(by_field["date_of_birth"][col], "")
        evidence = score.read_csv_rows(out_dir / "forms-confidence-evidence.csv")
        hard = [r for r in evidence if r["severity"] == "hard"]
        self.assertEqual(len(hard), 1)
        self.assertEqual(hard[0]["block_kind"], "VALUE")
        self.assertEqual(hard[0]["status"], "missing")
        summary = (out_dir / "forms-summary.md").read_text(encoding="utf-8")
        self.assertIn("không so sánh được", summary)
        self.assertIn("schema_ok: không", summary)

    def test_first5_mismatch_stops_unless_acked(self):
        blocks = self._full_blocks()
        blocks += kv("k30", "v30", "Totally unknown:", "z", 0.02, kconf=90.0, vconf=85.0)
        code, out_dir, _ = self._run(blocks)
        self.assertEqual(code, 2)
        self.assertFalse((out_dir / "forms-summary.md").exists())
        self.assertTrue((out_dir / "forms-first5-check.csv").exists())

        code, out_dir, _ = self._run(blocks, extra_args=["--ack-first5-warnings"])
        self.assertEqual(code, 0)
        summary = (out_dir / "forms-summary.md").read_text(encoding="utf-8")
        self.assertIn("first5_key_mismatch", summary)
        self.assertIn("Có cặp lệch", summary)
        # key la van la unmapped, khong tinh dung
        unmapped = score.read_csv_rows(out_dir / "forms-unmapped-keys.csv")
        self.assertIn("totally unknown", {r["key_normalized"] for r in unmapped})

    def test_missing_raw_without_allow_partial_fails(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        raw_dir = root / "raw"
        raw_dir.mkdir()
        write_raw(raw_dir / "raw1.json", leave_blocks())
        code = score.main(["--feature", "forms", "--raw-dir", str(raw_dir),
                           "--out-dir", str(root / "out"), "--pairs-out", str(root / "p.csv")])
        self.assertEqual(code, 1)

    def test_wrong_feature_raw_is_rejected(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        raw_dir = root / "raw"
        raw_dir.mkdir()
        write_raw(raw_dir / "raw1.json", leave_blocks(), feature="QUERIES")
        code = score.main(["--feature", "forms", "--raw-dir", str(raw_dir),
                           "--out-dir", str(root / "out"), "--pairs-out", str(root / "p.csv"),
                           "--allow-partial"])
        self.assertEqual(code, 1)

    def test_queries_reference_in_comparison_when_present(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        raw_dir = root / "raw"
        raw_dir.mkdir()
        write_raw(raw_dir / "raw1.json", leave_blocks())
        out_dir = root / "out"
        out_dir.mkdir()
        with open(out_dir / "queries-slots.csv", "w", encoding="utf-8", newline="") as fh:
            fh.write("file,label,confidence\n")
            fh.write("a.pdf,correct,99\n")
            fh.write("a.pdf,wrong,60\n")
            fh.write("a.pdf,blank,\n")
        with open(out_dir / "queries-timing.csv", "w", encoding="utf-8", newline="") as fh:
            fh.write("file,route,status,latency_seconds,started_at,finished_at,region,label\n")
            fh.write("a.pdf,sync,ok,2.5,2026-12-30T11:58:04.765Z,2026-12-30T11:58:07.265Z,us-east-1,bench\n")
            fh.write("b.pdf,async,ok,5.0,2026-12-30T11:56:45.006Z,2026-12-30T11:56:50.006Z,us-east-1,bench\n")
        code = score.main(["--feature", "forms", "--raw-dir", str(raw_dir), "--out-dir", str(out_dir),
                           "--pairs-out", str(root / "p.csv"), "--allow-partial"])
        self.assertEqual(code, 0)
        summary = (out_dir / "forms-summary.md").read_text(encoding="utf-8")
        self.assertIn("1/3 (33.3%)", summary)
        self.assertIn("2.50 (n = 1)", summary)
        self.assertIn("2026-12-30T11:58:04.765Z", summary)


class RunnerTests(unittest.TestCase):
    class FakeTextract:
        def __init__(self):
            self.calls = []
            self.pages = [
                {"JobStatus": "IN_PROGRESS"},
                {"JobStatus": "SUCCEEDED", "Blocks": [{"Id": "b1"}], "NextToken": "tok1"},
                {"JobStatus": "SUCCEEDED", "Blocks": [{"Id": "b2"}], "DocumentMetadata": {"Pages": 2}},
            ]

        def analyze_document(self, **kwargs):
            self.calls.append(("analyze_document", kwargs))
            return {"Blocks": [{"Id": "x"}]}

        def start_document_analysis(self, **kwargs):
            self.calls.append(("start_document_analysis", kwargs))
            return {"JobId": "job-1"}

        def get_document_analysis(self, **kwargs):
            self.calls.append(("get_document_analysis", kwargs))
            return self.pages.pop(0)

    def test_run_sync_forms_sends_feature_types_only(self):
        fake = self.FakeTextract()
        item = {"s3_input_key": "benchmark/inputs/forms/a.jpg"}
        res = run_queries.run_sync(fake, "bkt", item, None, feature="FORMS")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["api_calls"], 1)
        name, kwargs = fake.calls[0]
        self.assertEqual(name, "analyze_document")
        self.assertEqual(kwargs["FeatureTypes"], ["FORMS"])
        self.assertNotIn("QueriesConfig", kwargs)
        self.assertEqual(kwargs["Document"], {"S3Object": {"Bucket": "bkt", "Name": "benchmark/inputs/forms/a.jpg"}})

    def test_run_sync_queries_default_keeps_queries_config(self):
        fake = self.FakeTextract()
        item = {"s3_input_key": "k"}
        queries = [{"Text": "Q?", "Alias": "A"}]
        run_queries.run_sync(fake, "bkt", item, queries)
        _, kwargs = fake.calls[0]
        self.assertEqual(kwargs["FeatureTypes"], ["QUERIES"])
        self.assertEqual(kwargs["QueriesConfig"], {"Queries": queries})

    def test_run_async_forms_paginates_and_counts(self):
        fake = self.FakeTextract()
        item = {"s3_input_key": "k"}
        res = run_queries.run_async(fake, "bkt", item, None, timeout=30.0, poll_interval=0.0, feature="FORMS")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["job"]["job_id"], "job-1")
        self.assertEqual(res["job"]["job_status"], "SUCCEEDED")
        self.assertEqual(res["job"]["poll_count"], 2)
        self.assertEqual(res["job"]["next_token_pages"], 1)
        self.assertEqual(res["api_calls"], 4)
        self.assertEqual(res["response"]["Blocks"], [{"Id": "b1"}, {"Id": "b2"}])
        names = [c[0] for c in fake.calls]
        self.assertEqual(names, ["start_document_analysis", "get_document_analysis",
                                 "get_document_analysis", "get_document_analysis"])
        start_kwargs = fake.calls[0][1]
        self.assertEqual(start_kwargs["FeatureTypes"], ["FORMS"])
        self.assertNotIn("QueriesConfig", start_kwargs)
        self.assertEqual(fake.calls[3][1], {"JobId": "job-1", "NextToken": "tok1"})

    def test_run_one_passes_feature(self):
        fake = self.FakeTextract()
        ctx = {"textract": fake, "bucket": "bkt"}
        args = SimpleNamespace(async_timeout=30.0, poll_interval=0.0)
        item = {"route": "sync", "s3_input_key": "k"}
        res = run_queries.run_one(ctx, item, None, args, feature="FORMS")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(fake.calls[0][1]["FeatureTypes"], ["FORMS"])

    def test_run_forms_build_raw_and_paths(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        raw_local = root / "raw.json"
        raw_local.write_text("{}", encoding="utf-8")
        ctx = {"region": "us-east-1", "account_id": "123", "bucket": "bkt"}
        item = {"file": "a.jpg", "doc_type": "leave-application", "route": "sync", "pages": 1,
                "s3_input_key": "benchmark/inputs/forms/a.jpg"}
        args = SimpleNamespace(label="bench")
        res = {"status": "ok", "response": {"Blocks": []}, "api_calls": 1,
               "started_at": "s", "finished_at": "e", "t_start": 1.0, "t_end": 2.0, "job": None}
        doc = run_forms.build_raw(ctx, item, res, args, raw_local, "benchmark/raw/forms/a.json", "rid", 200)
        self.assertEqual(doc["response"], {"Blocks": []})
        meta = doc["metadata"]
        self.assertEqual(meta["feature"], "FORMS")
        self.assertEqual(meta["feature_types"], ["FORMS"])
        self.assertEqual(meta["route"], "sync")
        self.assertEqual(meta["label"], "bench")
        self.assertEqual(meta["input_s3_key"], "benchmark/inputs/forms/a.jpg")
        self.assertIsNone(meta["async"])
        self.assertEqual(meta["latency_seconds"], 1.0)

    def test_plan_table_smoke(self):
        plan, gt_rows, _ = build_plan_checked()
        lines = run_forms.plan_table(plan, gt_rows)
        text = "\n".join(lines)
        self.assertIn("319 slot cham duoc", text)
        self.assertIn("20 sync 1 trang (168 slot)", text)
        self.assertIn("10 async nhieu trang (151 slot)", text)
        self.assertIn('FeatureTypes = ["FORMS"], khong gui QueriesConfig.', text)
        self.assertEqual(run_forms.BENCH_RAW_DIR, ROOT / "evidence" / "w4" / "sv1" / "raw" / "forms")
        self.assertEqual(run_forms.BENCH_TIMING_CSV, ROOT / "benchmark" / "results" / "forms-timing.csv")


if __name__ == "__main__":
    unittest.main(verbosity=2)
