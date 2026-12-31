"""Trich cap KEY-VALUE tu Blocks FORMS cua Textract theo protocol muc 7.1, 7.2, 7.3, 7.5.

Khong ghep theo hinh hoc. Khong goi AWS. Khong doan field theo ten gan giong.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

from align_ground_truth import COMPARISON_MODE, ROOT, normalize

KEY_MAP_PATH = ROOT / "benchmark" / "forms-key-map.csv"
KEY_MAP_COLUMNS = ["label_raw", "key_normalized", "field"]
EXPECTED_KEY_MAP_ROWS = 50
EXPECTED_KEY_MAP_KEYS = 50
EXPECTED_KEY_MAP_FIELDS = 50
FIRST_N_CHECK = 5


class KeyMapError(ValueError):
    pass


def normalize_key(text):
    """NFKC, trim, gop khoang trang, bo ':' o cuoi, lowercase (muc 7.1)."""
    value = normalize(str(text or ""))
    while value.endswith(":"):
        value = value[:-1].rstrip()
    return value.lower()


def normalize_value(text):
    """Chuan hoa chung muc 4; khong bo ':' o value."""
    return normalize(str(text or ""))


def load_key_map(path=KEY_MAP_PATH):
    """Doc forms-key-map.csv, kiem 50 key 1:1 voi 50 field cua COMPARISON_MODE."""
    path = Path(path)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != KEY_MAP_COLUMNS:
            raise KeyMapError(
                f"{path.name}: header phai la {','.join(KEY_MAP_COLUMNS)}, dang thay {reader.fieldnames}"
            )
        rows = [r for r in reader if any((r.get(c) or "").strip() for c in KEY_MAP_COLUMNS)]
    errors = []
    if len(rows) != EXPECTED_KEY_MAP_ROWS:
        errors.append(f"{path.name}: can {EXPECTED_KEY_MAP_ROWS} dong, dang co {len(rows)}")
    key_map = {}
    field_owner = {}
    for line_no, row in enumerate(rows, 2):
        label_raw = (row.get("label_raw") or "").strip()
        key_norm = (row.get("key_normalized") or "").strip()
        field = (row.get("field") or "").strip()
        if not label_raw or not key_norm or not field:
            errors.append(f"{path.name} dong {line_no}: thieu cot")
            continue
        if normalize_key(label_raw) != key_norm:
            errors.append(
                f"{path.name} dong {line_no}: key_normalized {key_norm!r} != normalize_key(label_raw) "
                f"{normalize_key(label_raw)!r}"
            )
        if normalize_key(key_norm) != key_norm:
            errors.append(f"{path.name} dong {line_no}: key_normalized chua chuan hoa: {key_norm!r}")
        if key_norm in key_map:
            errors.append(f"{path.name} dong {line_no}: key trung {key_norm!r}")
            continue
        if field in field_owner:
            errors.append(
                f"{path.name} dong {line_no}: field {field!r} map boi hai key ({field_owner[field]!r}, {key_norm!r})"
            )
            continue
        if field not in COMPARISON_MODE:
            errors.append(f"{path.name} dong {line_no}: field {field!r} khong co trong COMPARISON_MODE")
        key_map[key_norm] = {"label_raw": label_raw, "key_normalized": key_norm, "field": field}
        field_owner[field] = key_norm
    if len(key_map) != EXPECTED_KEY_MAP_KEYS:
        errors.append(f"{path.name}: can {EXPECTED_KEY_MAP_KEYS} key duy nhat, dang co {len(key_map)}")
    if len(field_owner) != EXPECTED_KEY_MAP_FIELDS:
        errors.append(f"{path.name}: can {EXPECTED_KEY_MAP_FIELDS} field duy nhat, dang co {len(field_owner)}")
    missing = sorted(set(COMPARISON_MODE) - set(field_owner))
    extra = sorted(set(field_owner) - set(COMPARISON_MODE))
    if missing:
        errors.append("field trong COMPARISON_MODE thieu o key map: " + ", ".join(missing))
    if extra:
        errors.append("field trong key map khong co trong COMPARISON_MODE: " + ", ".join(extra))
    if errors:
        raise KeyMapError("; ".join(errors[:8]))
    return key_map


def pair_sort_key(pair):
    """Thu tu doc: (page, key_top, key_left, block_id) tang dan (muc 7.3)."""
    top = pair.get("key_top")
    left = pair.get("key_left")
    return (
        pair.get("page") or 0,
        float("inf") if top is None else float(top),
        float("inf") if left is None else float(left),
        pair.get("block_id") or "",
    )


def _geometry(block):
    box = (block.get("Geometry") or {}).get("BoundingBox") or {}
    return box.get("Top"), box.get("Left")


def _raw_confidence(block):
    return block.get("Confidence") if "Confidence" in block else None


def _word_texts(block, by_id, warn, role):
    """Noi Text cac WORD con theo dung thu tu Ids cua Relationships CHILD."""
    parts = []
    block_id = block.get("Id") or ""
    for rel in block.get("Relationships") or []:
        if rel.get("Type") != "CHILD":
            continue
        for rid in rel.get("Ids") or []:
            child = by_id.get(rid)
            if child is None:
                warn("dangling_child", block_id, f"{role}: CHILD tro toi Id khong co trong raw: {rid}")
                continue
            if child.get("BlockType") == "WORD":
                text = child.get("Text")
                if text:
                    parts.append(str(text))
            else:
                warn(
                    "non_word_child",
                    block_id,
                    f"{role}: CHILD {rid} la {child.get('BlockType')}, chi lay WORD nen bo qua",
                )
    return " ".join(parts).strip()


def extract_key_values(blocks, file_label=""):
    """Tra ve (pairs, key_without_value, value_without_key, warnings, stats).

    pairs: cap KEY-VALUE theo Relationships type VALUE, sap theo pair_sort_key.
    Moi pair giu key_raw, key_normalized, value_raw, value_normalized,
    key_confidence, value_confidence (gia tri tho tu block, None neu thieu),
    page, key_top, key_left, block_id (Id block KEY), value_block_id.
    """
    by_id = {b["Id"]: b for b in blocks if b.get("Id")}
    kv_blocks = [b for b in blocks if b.get("BlockType") == "KEY_VALUE_SET"]
    key_blocks = [b for b in kv_blocks if "KEY" in (b.get("EntityTypes") or [])]
    value_blocks = [b for b in kv_blocks if "VALUE" in (b.get("EntityTypes") or [])]
    value_by_id = {b["Id"]: b for b in value_blocks if b.get("Id")}
    warnings = []

    def warn(kind, block_id, detail):
        warnings.append({"file": file_label, "kind": kind, "block_id": block_id or "", "detail": detail})

    claimed = {}
    pairs = []
    key_without_value = []
    for kb in key_blocks:
        kid = kb.get("Id") or ""
        top, left = _geometry(kb)
        key_raw = _word_texts(kb, by_id, warn, f"KEY {kid}")
        key_record = {
            "block_id": kid,
            "page": kb.get("Page") or 0,
            "key_top": top,
            "key_left": left,
            "key_raw": key_raw,
            "key_normalized": normalize_key(key_raw),
            "key_confidence": _raw_confidence(kb),
        }
        target = None
        target_id = None
        for rel in kb.get("Relationships") or []:
            if rel.get("Type") != "VALUE":
                continue
            for rid in rel.get("Ids") or []:
                if rid in value_by_id:
                    if target is not None:
                        warn(
                            "multiple_value_references",
                            kid,
                            f"KEY tro toi nhieu VALUE ({target_id}, {rid}); dung VALUE dau tien",
                        )
                        continue
                    target = value_by_id[rid]
                    target_id = rid
                elif rid in by_id:
                    warn(
                        "value_target_not_value",
                        kid,
                        f"VALUE relationship tro toi block {rid} khong phai KEY_VALUE_SET loai VALUE",
                    )
                else:
                    warn("dangling_relationship", kid, f"VALUE relationship tro toi Id khong co trong raw: {rid}")
        if target is None:
            key_without_value.append(key_record)
            continue
        vid = target.get("Id") or ""
        if vid in claimed:
            warn(
                "duplicate_value_reference",
                kid,
                f"VALUE {vid} da thuoc KEY {claimed[vid]}; KEY nay khong co cap",
            )
            key_without_value.append(key_record)
            continue
        claimed[vid] = kid
        value_raw = _word_texts(target, by_id, warn, f"VALUE {vid}")
        vtop, vleft = _geometry(target)
        pairs.append(
            {
                "block_id": kid,
                "value_block_id": vid,
                "page": kb.get("Page") or target.get("Page") or 0,
                "key_top": top,
                "key_left": left,
                "value_top": vtop,
                "value_left": vleft,
                "key_raw": key_raw,
                "key_normalized": key_record["key_normalized"],
                "value_raw": value_raw,
                "value_normalized": normalize_value(value_raw),
                "key_confidence": key_record["key_confidence"],
                "value_confidence": _raw_confidence(target),
            }
        )

    value_without_key = []
    for vb in value_blocks:
        vid = vb.get("Id") or ""
        if not vid or vid in claimed:
            continue
        vtop, vleft = _geometry(vb)
        value_raw = _word_texts(vb, by_id, warn, f"VALUE {vid}")
        value_without_key.append(
            {
                "block_id": vid,
                "page": vb.get("Page") or 0,
                "value_top": vtop,
                "value_left": vleft,
                "value_raw": value_raw,
                "value_normalized": normalize_value(value_raw),
                "value_confidence": _raw_confidence(vb),
            }
        )

    pairs.sort(key=pair_sort_key)
    key_without_value.sort(key=lambda r: (r["page"] or 0, r["block_id"]))
    value_without_key.sort(key=lambda r: (r["page"] or 0, r["block_id"]))
    stats = {
        "kv_blocks": len(kv_blocks),
        "key_blocks": len(key_blocks),
        "value_blocks": len(value_blocks),
        "pairs": len(pairs),
        "key_without_value": len(key_without_value),
        "value_without_key": len(value_without_key),
    }
    return pairs, key_without_value, value_without_key, warnings, stats


def _confidence_state(block):
    """(state, value) cho Confidence cua mot block. state: ok/missing/not_numeric/out_of_range."""
    value = block.get("Confidence")
    if "Confidence" not in block or value is None:
        return "missing", None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        return "not_numeric", value
    number = float(value)
    if number < 0 or number > 100:
        return "out_of_range", number
    return "ok", number


def _is_present(block):
    return "Confidence" in block and block.get("Confidence") is not None


def check_confidence_schema(blocks, file_label="", raw_file=""):
    """Kiem tra muc 7.5 tren raw: KEY_VALUE_SET KEY/VALUE co Confidence, trong 0-100 khong;
    WORD con cua KEY/VALUE co Confidence khong (chi ghi nhan)."""
    by_id = {b["Id"]: b for b in blocks if b.get("Id")}
    kv_blocks = [b for b in blocks if b.get("BlockType") == "KEY_VALUE_SET"]
    key_blocks = [b for b in kv_blocks if "KEY" in (b.get("EntityTypes") or [])]
    value_blocks = [b for b in kv_blocks if "VALUE" in (b.get("EntityTypes") or [])]
    unknown_blocks = [
        b for b in kv_blocks
        if "KEY" not in (b.get("EntityTypes") or []) and "VALUE" not in (b.get("EntityTypes") or [])
    ]
    word_ids = []
    seen = set()
    for b in kv_blocks:
        for rel in b.get("Relationships") or []:
            if rel.get("Type") != "CHILD":
                continue
            for rid in rel.get("Ids") or []:
                child = by_id.get(rid)
                if child is not None and child.get("BlockType") == "WORD" and rid not in seen:
                    seen.add(rid)
                    word_ids.append(rid)
    word_blocks = [by_id[wid] for wid in word_ids]

    kinds = {}
    violations = []

    def add_violation(block, kind, state, value, severity="hard"):
        violations.append(
            {
                "file": file_label,
                "raw_file": raw_file,
                "block_id": block.get("Id") or "",
                "block_kind": kind,
                "page": block.get("Page") or "",
                "confidence_present": "yes" if _is_present(block) else "no",
                "confidence_value": value if value is not None else "",
                "status": state,
                "severity": severity,
            }
        )

    for kind, blist in (("KEY", key_blocks), ("VALUE", value_blocks), ("WORD", word_blocks)):
        summary = {
            "blocks": len(blist),
            "ok": 0,
            "missing": 0,
            "not_numeric": 0,
            "out_of_range": 0,
            "min": None,
            "max": None,
        }
        for block in blist:
            state, value = _confidence_state(block)
            summary[state] += 1
            if state == "ok":
                summary["min"] = value if summary["min"] is None else min(summary["min"], value)
                summary["max"] = value if summary["max"] is None else max(summary["max"], value)
            else:
                add_violation(block, kind, state, value, severity="info" if kind == "WORD" else "hard")
        kinds[kind] = summary
    for block in unknown_blocks:
        add_violation(block, "UNKNOWN", "unknown_entity_types", None)

    schema_ok = (
        all(kinds[k][s] == 0 for k in ("KEY", "VALUE") for s in ("missing", "not_numeric", "out_of_range"))
        and not unknown_blocks
    )
    return {
        "file": file_label,
        "raw_file": raw_file,
        "schema_ok": schema_ok,
        "key_blocks": len(key_blocks),
        "value_blocks": len(value_blocks),
        "kinds": kinds,
        "violations": violations,
    }


def combine_schema(per_file):
    """Gop ket qua kiem schema tung file. WORD chi ghi nhan, khong quyet dinh schema_ok."""
    violations = [v for r in per_file for v in r["violations"]]
    total_key = sum(r["key_blocks"] for r in per_file)
    total_value = sum(r["value_blocks"] for r in per_file)
    schema_ok = all(r["schema_ok"] for r in per_file) and total_key > 0 and total_value > 0
    word_blocks = sum(r["kinds"]["WORD"]["blocks"] for r in per_file)
    word_ok = sum(r["kinds"]["WORD"]["ok"] for r in per_file)
    return {
        "schema_ok": schema_ok,
        "per_file": per_file,
        "violations": violations,
        "total_key": total_key,
        "total_value": total_value,
        "word_blocks": word_blocks,
        "word_with_confidence": word_ok,
        "min_key": _min_over(per_file, "KEY", "min"),
        "max_key": _max_over(per_file, "KEY", "max"),
        "min_value": _min_over(per_file, "VALUE", "min"),
        "max_value": _max_over(per_file, "VALUE", "max"),
    }


def _min_over(per_file, kind, field):
    vals = [r["kinds"][kind][field] for r in per_file if r["kinds"][kind][field] is not None]
    return min(vals) if vals else None


def _max_over(per_file, kind, field):
    vals = [r["kinds"][kind][field] for r in per_file if r["kinds"][kind][field] is not None]
    return max(vals) if vals else None


def first_five_check(pairs, key_map, file_label="", n=FIRST_N_CHECK):
    """Kiem n cap dau (theo thu tu doc) cua mot file xem key co trong forms-key-map.csv khong."""
    rows = []
    for i, pair in enumerate(sorted(pairs, key=pair_sort_key)[:n], 1):
        entry = key_map.get(pair["key_normalized"])
        rows.append(
            {
                "file": file_label,
                "position": i,
                "block_id": pair["block_id"],
                "page": pair["page"],
                "key_raw": pair["key_raw"],
                "key_normalized": pair["key_normalized"],
                "matched_field": entry["field"] if entry else "",
                "status": "ok" if entry else "mismatch",
            }
        )
    return rows


def map_pairs_to_fields(pairs, key_map, doc_type_fields):
    """Tra ve (mapped, unmapped). mapped: pair them 'field'. unmapped co 'reason'."""
    mapped = []
    unmapped = []
    for pair in pairs:
        base = {
            "file": pair.get("file", ""),
            "doc_type": pair.get("doc_type", ""),
            "page": pair["page"],
            "block_id": pair["block_id"],
            "key_raw": pair["key_raw"],
            "key_normalized": pair["key_normalized"],
            "value_raw": pair["value_raw"],
            "value_normalized": pair["value_normalized"],
            "key_confidence": pair["key_confidence"],
            "value_confidence": pair["value_confidence"],
            "mapped_field": "",
        }
        entry = key_map.get(pair["key_normalized"])
        if entry is None:
            unmapped.append({**base, "reason": "key_not_in_map"})
            continue
        if entry["field"] not in doc_type_fields:
            unmapped.append({**base, "reason": "field_not_in_doc_type", "mapped_field": entry["field"]})
            continue
        mapped.append({**pair, "field": entry["field"]})
    return mapped, unmapped


def values_equal(a, b, comparison_mode):
    if comparison_mode == "casefold":
        return a.casefold() == b.casefold()
    if comparison_mode == "exact_case":
        return a == b
    raise ValueError(f"comparison_mode khong hop le: {comparison_mode}")


def match_file_pairs(gt_rows, mapped_pairs):
    """Ghep slot GT voi cap FORMS theo muc 7.3, trong pham vi mot file.

    Tra ve (matched, extras). matched: {(field, occurrence_index): (pair, pair_source, slot_row)}.
    pair_source: 'exact' (gia tri bang nhau theo comparison_mode) hoac 'order' (ghep theo thu tu).
    extras: cap FORMS da map field ma khong con slot GT nao.
    """
    slots_by_field = defaultdict(list)
    for row in gt_rows:
        if row.get("scorable") == "yes":
            slots_by_field[row["field"]].append(row)
    pairs_by_field = defaultdict(list)
    for pair in mapped_pairs:
        pairs_by_field[pair["field"]].append(pair)

    matched = {}
    extras = []
    for field in sorted(set(slots_by_field) | set(pairs_by_field)):
        slots = sorted(slots_by_field.get(field, []), key=lambda r: int(r["occurrence_index"]))
        pairs = sorted(pairs_by_field.get(field, []), key=pair_sort_key)
        used_slots = set()
        used_pairs = set()
        # Buoc 3: ghep chinh xac truoc, cap di theo thu tu doc, slot lay occurrence_index nho nhat.
        for pi, pair in enumerate(pairs):
            for si, slot in enumerate(slots):
                if si in used_slots:
                    continue
                if values_equal(pair["value_normalized"], slot["gt_normalized"], slot["comparison_mode"]):
                    used_pairs.add(pi)
                    used_slots.add(si)
                    matched[(field, int(slot["occurrence_index"]))] = (pair, "exact", slot)
                    break
        # Buoc 4: phan con lai ghep theo thu tu occurrence_index va thu tu doc.
        rest_slots = [si for si in range(len(slots)) if si not in used_slots]
        rest_pairs = [pi for pi in range(len(pairs)) if pi not in used_pairs]
        for si, pi in zip(rest_slots, rest_pairs):
            slot = slots[si]
            used_slots.add(si)
            used_pairs.add(pi)
            matched[(field, int(slot["occurrence_index"]))] = (pairs[pi], "order", slot)
        # Buoc 5: cap du.
        for pi, pair in enumerate(pairs):
            if pi not in used_pairs:
                extras.append(pair)
    return matched, extras
