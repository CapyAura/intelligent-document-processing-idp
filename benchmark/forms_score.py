"""Cham diem FORMS tu raw JSON cua Textract (offline, khong goi AWS).

Doc raw theo protocol muc 7.1-7.5, cham tren gt-aligned.csv voi forms-key-map.csv.
Xuat: forms-slots.csv, forms-pairs.csv (benchmark/forms-pairs.csv), forms-unmapped-keys.csv,
forms-extra-pairs.csv, forms-structural-errors.csv, forms-first5-check.csv,
forms-confidence-schema.csv, forms-confidence-evidence.csv, forms-excluded.csv,
forms-summary.md.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from align_ground_truth import ROOT  # noqa: E402
from bench_plan import DOC_TYPE_ORDER, build_plan_checked, file_format  # noqa: E402
from forms_extract import (  # noqa: E402
    KeyMapError,
    check_confidence_schema,
    combine_schema,
    extract_key_values,
    first_five_check,
    load_key_map,
    map_pairs_to_fields,
    match_file_pairs,
)
from queries_extract import classify, confidence_stats  # noqa: E402
from score import (  # noqa: E402
    CAVEAT,
    EXCLUDED_COLUMNS,
    LOW_CONFIDENCE_THRESHOLD,
    REQUIRED_LINE,
    TIMING_CSV_NAME,
    ScoreError,
    check_gt_modes,
    count_labels,
    doc_type_table,
    field_table,
    fmt_num,
    latency_group,
    load_timing,
    md_table,
    ratio,
    read_csv_rows,
    simple_group_table,
    write_csv_rows,
)

DEFAULT_FORMS_RAW_DIR = ROOT / "evidence" / "w4" / "sv1" / "raw" / "forms"
DEFAULT_PAIRS_OUT = ROOT / "benchmark" / "forms-pairs.csv"
FORMS_TIMING_CSV = "forms-timing.csv"
EXPECTED_GT_ROWS = 320
EXPECTED_SCORABLE = 319
EXPECTED_EXCLUDED = 1
NOT_COMPARABLE = "không so sánh được"

FORMS_SLOT_COLUMNS = [
    "file",
    "doc_type",
    "alias",
    "occurrence_index",
    "field",
    "gt_page",
    "gt_aligned",
    "comparison_mode",
    "answer_raw",
    "answer_normalized",
    "key_raw",
    "key_normalized",
    "key_confidence",
    "value_confidence",
    "pair_confidence",
    "page",
    "key_block_id",
    "value_block_id",
    "pair_source",
    "label",
    "route",
    "latency_seconds",
    "raw_file",
]
PAIRS_COLUMNS = [
    "file",
    "doc_type",
    "field",
    "occurrence_index",
    "page",
    "key_raw",
    "key_normalized",
    "value_raw",
    "value_normalized",
    "key_confidence",
    "value_confidence",
    "block_id",
    "pair_source",
]
EXTRA_COLUMNS = [
    "file",
    "doc_type",
    "field",
    "page",
    "block_id",
    "key_raw",
    "key_normalized",
    "value_raw",
    "value_normalized",
    "key_confidence",
    "value_confidence",
]
UNMAPPED_COLUMNS = [
    "file",
    "doc_type",
    "page",
    "block_id",
    "key_raw",
    "key_normalized",
    "value_raw",
    "value_normalized",
    "key_confidence",
    "value_confidence",
    "reason",
    "mapped_field",
]
STRUCTURAL_COLUMNS = ["file", "kind", "page", "block_id", "text", "confidence"]
FIRST5_COLUMNS = ["file", "position", "block_id", "page", "key_raw", "key_normalized", "matched_field", "status"]
CONF_SCHEMA_COLUMNS = [
    "file",
    "raw_file",
    "schema_ok",
    "kind",
    "blocks",
    "ok",
    "missing",
    "not_numeric",
    "out_of_range",
    "min",
    "max",
]
CONF_EVIDENCE_COLUMNS = [
    "file",
    "raw_file",
    "block_id",
    "block_kind",
    "page",
    "confidence_present",
    "confidence_value",
    "status",
    "severity",
]

CONF_ROWS = [
    ("n (slot có confidence)", "Số slot Đúng hoặc Sai có confidence khác null", "n"),
    ("Slot đã trả lời nhưng thiếu confidence", "Số slot Đúng hoặc Sai có confidence null", "missing"),
    ("Mean confidence nhóm Đúng", "Tổng confidence các câu Đúng / số câu Đúng đã trả lời", "mean_correct"),
    ("Median confidence nhóm Đúng", "Trung vị confidence các câu Đúng", "median_correct"),
    ("Mean confidence nhóm Sai", "Tổng confidence các câu Sai / số câu Sai đã trả lời", "mean_wrong"),
    ("Median confidence nhóm Sai", "Trung vị confidence các câu Sai", "median_wrong"),
    (
        "false_high_rate (Sai có confidence ≥ 80 / tổng Sai đã trả lời)",
        "Số câu Sai có confidence ≥ 80 / tổng số câu Sai đã trả lời",
        "false_high",
    ),
    (
        "missed_low_rate (Đúng có confidence < 80 / tổng Đúng đã trả lời)",
        "Số câu Đúng có confidence < 80 / tổng số câu Đúng đã trả lời",
        "missed_low",
    ),
    ("Mean confidence mọi slot đã trả lời", "Tổng confidence mọi slot đã trả lời / n", "mean_all"),
    ("Median confidence mọi slot đã trả lời", "Trung vị confidence mọi slot đã trả lời", "median_all"),
    ("Min confidence", "Giá trị nhỏ nhất trong mọi slot đã trả lời", "min_all"),
    ("Max confidence", "Giá trị lớn nhất trong mọi slot đã trả lời", "max_all"),
]


def _rel(path):
    path = Path(path)
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)


def _conf_value(cs, key):
    if cs is None:
        return "-"
    if key == "n":
        return str(cs["n"])
    if key == "missing":
        return str(cs["answered_without_confidence"])
    if key in ("mean_correct", "median_correct"):
        return f"{fmt_num(cs[key])} (n = {cs['n_correct']})"
    if key in ("mean_wrong", "median_wrong"):
        return f"{fmt_num(cs[key])} (n = {cs['n_wrong']})"
    if key == "false_high":
        return ratio(cs["false_high_num"], cs["false_high_den"])
    if key == "missed_low":
        return ratio(cs["missed_low_num"], cs["missed_low_den"])
    if key in ("mean_all", "median_all"):
        return f"{fmt_num(cs[key])} (n = {cs['n']})"
    return fmt_num(cs[key])


def _conf_number(raw, enabled):
    if not enabled or raw is None or isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return None
    return float(raw)


def resolve_forms_raws(raw_dir, raw_map_path, sample_files):
    """Tra ve (by_sample, errored, skipped).

    by_sample: {sample_file: (path, meta, blocks)} cho raw co du Blocks.
    errored: {sample_file: (path, meta)} cho raw co trong thu muc nhung status khac ok.
    skipped: ten file raw probe.
    """
    mapping_override = {}
    if raw_map_path:
        with open(raw_map_path, encoding="utf-8") as fh:
            mapping_override = json.load(fh)
    by_sample, errored, skipped = {}, {}, []
    for path in sorted(Path(raw_dir).glob("*.json")):
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        if isinstance(doc, dict) and "response" in doc:
            meta = doc.get("metadata") or {}
            response = doc.get("response")
        else:
            meta, response = {}, doc
        if meta.get("label") == "probe":
            skipped.append(path.name)
            continue
        if meta.get("feature") not in (None, "FORMS"):
            raise ScoreError(f"{path.name}: feature = {meta.get('feature')}, khong phai FORMS")
        target = None
        if path.name in mapping_override:
            target = mapping_override[path.name]
        elif meta.get("file"):
            target = meta["file"]
        elif path.stem in sample_files:
            target = path.stem
        else:
            for name in sample_files:
                if Path(name).stem == path.stem:
                    target = name
                    break
        if target is None:
            raise ScoreError(f"{path.name}: khong biet raw nay cua file mau nao; them vao --raw-map")
        if target not in sample_files:
            raise ScoreError(f"{path.name}: map toi {target}, khong co trong gt-aligned.csv")
        if target in by_sample or target in errored:
            raise ScoreError(f"file {target} co hai raw: {path.name} va raw truoc do")
        blocks = response.get("Blocks") if isinstance(response, dict) else None
        status_ok = meta.get("status") in (None, "ok")
        job_status = response.get("JobStatus") if isinstance(response, dict) else None
        if not status_ok or not isinstance(blocks, list) or (job_status and job_status != "SUCCEEDED"):
            errored[target] = (path, meta)
            continue
        by_sample[target] = (path, meta, blocks)
    return by_sample, errored, skipped


def build_forms_rows(plan, gt_rows, raw_by_sample, errored, timing_rows, key_map):
    timing_by_file = {}
    if timing_rows is not None:
        for row in timing_rows:
            if row.get("label", "bench") == "bench":
                timing_by_file[row["file"]] = row
    gt_by_file = defaultdict(list)
    for row in gt_rows:
        gt_by_file[row["file"]].append(row)
    doc_type_fields = defaultdict(set)
    for row in gt_rows:
        doc_type_fields[row["doc_type"]].add(row["field"])

    warnings, excluded_rows, per_file_schema, first5_rows, file_rows = [], [], [], [], []
    files_data = []
    for item in plan:
        name = item["file"]
        trow = timing_by_file.get(name)
        if name in raw_by_sample:
            path, meta, blocks = raw_by_sample[name]
            covered = True
        else:
            path, blocks = None, None
            meta = errored[name][1] if name in errored else None
            covered = False
        route = (trow or {}).get("route") or (meta or {}).get("route")
        if not route and not covered:
            route = item["route"]
        if route not in ("sync", "async"):
            route = "unmeasured"
        meta_ok = (meta or {}).get("status") in (None, "ok")
        latency = None
        timing_status = None
        if trow is not None:
            timing_status = trow.get("status")
            if covered and timing_status == "ok" and trow.get("latency_seconds") not in (None, ""):
                latency = float(trow["latency_seconds"])
        elif covered and meta is not None and meta_ok and meta.get("latency_seconds") is not None:
            latency = float(meta["latency_seconds"])
        if covered:
            status = timing_status or (meta or {}).get("status") or "ok"
        elif name in errored:
            status = "error"
        else:
            status = "missing"
        raw_file = _rel(path) if path is not None else ""
        file_rows.append(
            {
                "file": name,
                "route": route,
                "pages": item["pages"],
                "format": item["format"],
                "doc_type": item["doc_type"],
                "latency_seconds": latency,
                "started_at": (trow or {}).get("started_at") or (meta or {}).get("started_at"),
                "finished_at": (trow or {}).get("finished_at") or (meta or {}).get("finished_at"),
                "region": (trow or {}).get("region") or (meta or {}).get("region"),
                "status": status,
                "covered": covered,
            }
        )
        if not covered:
            continue
        pairs, kwv, vwk, file_warnings, stats = extract_key_values(blocks, file_label=name)
        warnings.extend(file_warnings)
        if stats["kv_blocks"] == 0:
            warnings.append(
                {
                    "file": name,
                    "kind": "no_key_value_blocks",
                    "block_id": "",
                    "detail": "Raw không có block KEY_VALUE_SET nào.",
                }
            )
        per_file_schema.append(check_confidence_schema(blocks, file_label=name, raw_file=raw_file))
        first5_rows.extend(first_five_check(pairs, key_map, file_label=name))
        enriched = [{**p, "file": name, "doc_type": item["doc_type"], "raw_file": raw_file} for p in pairs]
        mapped, unmapped = map_pairs_to_fields(enriched, key_map, doc_type_fields.get(item["doc_type"], set()))
        matched, extras = match_file_pairs(gt_by_file[name], mapped)
        files_data.append(
            {
                "name": name,
                "doc_type": item["doc_type"],
                "raw_file": raw_file,
                "route": route,
                "latency": latency,
                "gt_rows": gt_by_file[name],
                "matched": matched,
                "extras": extras,
                "unmapped": unmapped,
                "kwv": kwv,
                "vwk": vwk,
            }
        )

    schema_all = combine_schema(per_file_schema)
    conf_enabled = bool(per_file_schema) and schema_all["schema_ok"]

    slot_rows, pair_rows, extra_rows, unmapped_rows, structural_rows = [], [], [], [], []
    for fd in files_data:
        name, doc_type, raw_file = fd["name"], fd["doc_type"], fd["raw_file"]
        for row in fd["gt_rows"]:
            if row["scorable"] != "yes":
                excluded_rows.append(
                    {
                        "file": name,
                        "doc_type": doc_type,
                        "alias": row["alias"],
                        "occurrence_index": row["occurrence_index"],
                        "field": row["field"],
                        "page": row["page"],
                        "note": row.get("note", ""),
                        "raw_file": raw_file,
                    }
                )
                continue
            base = {
                "file": name,
                "doc_type": doc_type,
                "alias": row["alias"],
                "occurrence_index": row["occurrence_index"],
                "field": row["field"],
                "gt_page": row["page"],
                "gt_aligned": row["gt_normalized"],
                "comparison_mode": row["comparison_mode"],
            }
            hit = fd["matched"].get((row["field"], int(row["occurrence_index"])))
            if hit is None:
                slot_rows.append(
                    {
                        **base,
                        "answer_raw": "",
                        "answer_normalized": "",
                        "key_raw": "",
                        "key_normalized": "",
                        "key_confidence": None,
                        "value_confidence": None,
                        "pair_confidence": None,
                        "page": "",
                        "key_block_id": "",
                        "value_block_id": "",
                        "pair_source": "",
                        "label": "blank",
                        "route": fd["route"],
                        "latency_seconds": fd["latency"],
                        "raw_file": raw_file,
                    }
                )
                continue
            pair, pair_source, _slot = hit
            kc = _conf_number(pair["key_confidence"], conf_enabled)
            vc = _conf_number(pair["value_confidence"], conf_enabled)
            pc = min(kc, vc) if kc is not None and vc is not None else None
            label = classify(pair["value_normalized"], row["gt_normalized"], row["comparison_mode"])
            slot_rows.append(
                {
                    **base,
                    "answer_raw": pair["value_raw"],
                    "answer_normalized": pair["value_normalized"],
                    "key_raw": pair["key_raw"],
                    "key_normalized": pair["key_normalized"],
                    "key_confidence": kc,
                    "value_confidence": vc,
                    "pair_confidence": pc,
                    "page": pair["page"],
                    "key_block_id": pair["block_id"],
                    "value_block_id": pair["value_block_id"],
                    "pair_source": pair_source,
                    "label": label,
                    "route": fd["route"],
                    "latency_seconds": fd["latency"],
                    "raw_file": raw_file,
                }
            )
            pair_rows.append(
                {
                    "file": name,
                    "doc_type": doc_type,
                    "field": row["field"],
                    "occurrence_index": row["occurrence_index"],
                    "page": pair["page"],
                    "key_raw": pair["key_raw"],
                    "key_normalized": pair["key_normalized"],
                    "value_raw": pair["value_raw"],
                    "value_normalized": pair["value_normalized"],
                    "key_confidence": kc,
                    "value_confidence": vc,
                    "block_id": pair["block_id"],
                    "pair_source": pair_source,
                }
            )
        for pair in fd["extras"]:
            extra_rows.append(
                {
                    "file": name,
                    "doc_type": doc_type,
                    "field": pair["field"],
                    "page": pair["page"],
                    "block_id": pair["block_id"],
                    "key_raw": pair["key_raw"],
                    "key_normalized": pair["key_normalized"],
                    "value_raw": pair["value_raw"],
                    "value_normalized": pair["value_normalized"],
                    "key_confidence": _conf_number(pair["key_confidence"], conf_enabled),
                    "value_confidence": _conf_number(pair["value_confidence"], conf_enabled),
                }
            )
        for rec in fd["unmapped"]:
            unmapped_rows.append(
                {
                    "file": rec["file"],
                    "doc_type": rec["doc_type"],
                    "page": rec["page"],
                    "block_id": rec["block_id"],
                    "key_raw": rec["key_raw"],
                    "key_normalized": rec["key_normalized"],
                    "value_raw": rec["value_raw"],
                    "value_normalized": rec["value_normalized"],
                    "key_confidence": _conf_number(rec["key_confidence"], conf_enabled),
                    "value_confidence": _conf_number(rec["value_confidence"], conf_enabled),
                    "reason": rec["reason"],
                    "mapped_field": rec.get("mapped_field", ""),
                }
            )
        for rec in fd["kwv"]:
            structural_rows.append(
                {
                    "file": name,
                    "kind": "key_without_value",
                    "page": rec["page"],
                    "block_id": rec["block_id"],
                    "text": rec["key_raw"],
                    "confidence": _conf_number(rec["key_confidence"], conf_enabled),
                }
            )
        for rec in fd["vwk"]:
            structural_rows.append(
                {
                    "file": name,
                    "kind": "value_without_key",
                    "page": rec["page"],
                    "block_id": rec["block_id"],
                    "text": rec["value_raw"],
                    "confidence": _conf_number(rec["value_confidence"], conf_enabled),
                }
            )

    conf_schema_rows = []
    for s in per_file_schema:
        for kind in ("KEY", "VALUE", "WORD"):
            k = s["kinds"][kind]
            conf_schema_rows.append(
                {
                    "file": s["file"],
                    "raw_file": s["raw_file"],
                    "schema_ok": "yes" if s["schema_ok"] else "no",
                    "kind": kind,
                    "blocks": k["blocks"],
                    "ok": k["ok"],
                    "missing": k["missing"],
                    "not_numeric": k["not_numeric"],
                    "out_of_range": k["out_of_range"],
                    "min": k["min"],
                    "max": k["max"],
                }
            )
    conf_evidence_rows = list(schema_all["violations"])

    return {
        "slot_rows": slot_rows,
        "pair_rows": pair_rows,
        "extra_rows": extra_rows,
        "unmapped_rows": unmapped_rows,
        "structural_rows": structural_rows,
        "excluded_rows": excluded_rows,
        "first5_rows": first5_rows,
        "warnings": warnings,
        "file_rows": file_rows,
        "conf_schema_rows": conf_schema_rows,
        "conf_evidence_rows": conf_evidence_rows,
        "schema_all": schema_all,
        "conf_enabled": conf_enabled,
        "covered_files": len(files_data),
    }


def load_queries_reference(out_dir):
    """Tinh lai so Queries tu queries-slots.csv/queries-timing.csv trong out_dir (neu co)."""
    slots_path = Path(out_dir) / "queries-slots.csv"
    if not slots_path.is_file():
        return None
    q_rows = read_csv_rows(slots_path)
    conf_rows = []
    for r in q_rows:
        raw = r.get("confidence")
        conf_rows.append({"label": r.get("label"), "confidence": float(raw) if raw not in (None, "") else None})
    cs = confidence_stats(conf_rows, LOW_CONFIDENCE_THRESHOLD)
    c, w, b = count_labels(q_rows)
    sync = async_ = None
    timing = load_timing(out_dir, csv_name=TIMING_CSV_NAME)
    if timing is not None:
        pseudo = []
        for r in timing:
            if r.get("label", "bench") != "bench":
                continue
            lat = None
            if r.get("status") == "ok" and r.get("latency_seconds") not in (None, ""):
                lat = float(r["latency_seconds"])
            pseudo.append(
                {
                    "covered": True,
                    "latency_seconds": lat,
                    "route": r.get("route"),
                    "started_at": r.get("started_at"),
                    "finished_at": r.get("finished_at"),
                    "region": r.get("region"),
                }
            )
        sync = latency_group(pseudo, "sync")
        async_ = latency_group(pseudo, "async")
    return {"slots": len(q_rows), "c": c, "w": w, "b": b, "ans": c + w, "cs": cs, "sync": sync, "async": async_}


def render_forms_report(ctx):
    rows = ctx["slot_rows"]
    file_rows = ctx["file_rows"]
    qref = ctx["queries_ref"]
    total_slots = len(rows)
    c, w, b = count_labels(rows)
    ans = c + w
    conf_enabled = ctx["conf_enabled"]
    forms_cs = ctx["forms_cs"]
    schema = ctx["schema_all"]
    forms_sync = latency_group(file_rows, "sync")
    forms_async = latency_group(file_rows, "async")
    q_sync = (qref or {}).get("sync")
    q_async = (qref or {}).get("async")

    def conf_or_na(cs, key):
        if not conf_enabled or cs is None:
            return NOT_COMPARABLE
        return _conf_value(cs, key)

    def lat_cell(g, field):
        if not g or not g["n"]:
            return "-"
        return f"{fmt_num(g[field])} (n = {g['n']})"

    lines = []
    lines.append("# Kết quả đo FORMS (Task 3, Tuần 4)")
    lines.append("")
    lines.append(REQUIRED_LINE)
    lines.append("")
    if ctx["partial"]:
        lines.append(
            f"**BẢN KIỂM THỬ MỘT PHẦN, KHÔNG PHẢI KẾT QUẢ BENCHMARK.** "
            f"Chỉ chấm {ctx['covered_files']}/{ctx['planned_files']} file, "
            f"{total_slots}/{ctx['planned_slots']} slot; mọi mẫu số dưới đây chỉ tính phần đã chấm."
        )
        lines.append("")
        lines.append(f"Raw dùng để kiểm thử: {', '.join(ctx['raw_names'])}.")
        lines.append("")
    else:
        lines.append(f"Ngày chấm: {ctx['scored_at']} (UTC). Raw: {ctx['covered_files']}/{ctx['planned_files']} file.")
        lines.append("")
        if total_slots != ctx["planned_slots"]:
            lines.append(
                f"Đã chấm {total_slots}/{ctx['planned_slots']} slot chấm được; phần thiếu do file lỗi hoặc thiếu raw, "
                "không vào mẫu số."
            )
            lines.append("")

    lines.append("## Tổng quan")
    lines.append("")
    lines.append(f"- Accuracy: {ratio(c, total_slots)}")
    lines.append(f"- Coverage: {ratio(ans, total_slots)}")
    lines.append(f"- Đúng/đã trả lời: {ratio(c, ans)}")
    lines.append(f"- Đúng {c}, Sai {w}, Trống {b} trên {total_slots} slot chấm được.")
    lines.append("")
    lines.append(
        "Accuracy = đúng / slot chấm được; Coverage = đã trả lời / slot chấm được; "
        "Đúng/đã trả lời = đúng / (đúng + sai). Phần trăm 1 chữ số thập phân, luôn kèm tử/mẫu."
    )
    lines.append("")
    lines.append(
        "Đã trả lời (mục 7.4) = slot scorable có cặp KEY-VALUE map đúng field và value không rỗng sau chuẩn hoá. "
        "Trống = không có cặp nào sau bước ghép mục 7.3 hoặc value rỗng sau chuẩn hoá. "
        "unmapped_keys, extra_pairs, KEY không VALUE, VALUE không KEY nằm ở bảng riêng và không vào tử/mẫu accuracy/coverage."
    )
    lines.append("")

    cmp_rows = [
        ["Slot chấm được", "Số slot scorable của gt-aligned trong phần đã chấm", qref["slots"] if qref else "-", total_slots],
        ["Đúng", "Số slot nhãn correct", qref["c"] if qref else "-", c],
        ["Sai", "Số slot nhãn wrong", qref["w"] if qref else "-", w],
        ["Trống", "Số slot nhãn blank", qref["b"] if qref else "-", b],
        ["Đã trả lời", "Đúng + Sai", qref["ans"] if qref else "-", ans],
        [
            "Accuracy",
            "Đúng / Slot chấm được",
            ratio(qref["c"], qref["slots"]) if qref else "-",
            ratio(c, total_slots),
        ],
        [
            "Coverage",
            "Đã trả lời / Slot chấm được",
            ratio(qref["ans"], qref["slots"]) if qref else "-",
            ratio(ans, total_slots),
        ],
        [
            "Đúng/đã trả lời",
            "Đúng / (Đúng + Sai)",
            ratio(qref["c"], qref["ans"]) if qref else "-",
            ratio(c, ans),
        ],
    ]
    for label, formula, key in CONF_ROWS[:8]:
        cmp_rows.append([label, formula, _conf_value(qref["cs"], key) if qref else "-", conf_or_na(forms_cs, key)])
    cmp_rows += [
        [
            "Latency sync, mean (s)",
            "Trung bình latency các file sync có số đo; đo bằng time.perf_counter() quanh lời gọi API",
            lat_cell(q_sync, "mean"),
            lat_cell(forms_sync, "mean"),
        ],
        [
            "Latency sync, median (s)",
            "Trung vị latency các file sync",
            lat_cell(q_sync, "median"),
            lat_cell(forms_sync, "median"),
        ],
        [
            "Latency async, mean (s)",
            "Trung bình latency các file async có số đo; gồm StartDocumentAnalysis, poll và mọi trang NextToken",
            lat_cell(q_async, "mean"),
            lat_cell(forms_async, "mean"),
        ],
        [
            "Latency async, median (s)",
            "Trung vị latency các file async",
            lat_cell(q_async, "median"),
            lat_cell(forms_async, "median"),
        ],
    ]
    lines.append("## So sánh Queries và FORMS")
    lines.append("")
    lines.append(
        "Cùng 30 file mẫu và cùng ground truth `benchmark/gt-aligned.csv` (320 slot cấu hình, 1 excluded, 319 chấm được). "
        "Queries đo ở Task 2, FORMS đo ở Task 3; thời điểm đo và region ghi ở mục Latency. "
        "Cột Queries tính lại từ `queries-slots.csv` và `queries-timing.csv` trong thư mục kết quả."
    )
    lines.append("")
    lines += md_table(["Chỉ số", "Công thức", "Queries", "FORMS"], cmp_rows)
    lines.append("")
    if not conf_enabled:
        lines.append(
            "Confidence FORMS: không so sánh được vì kiểm tra schema raw mục 7.5 không đạt; phần Queries giữ nguyên."
        )
        lines.append("")

    lines.append("## Theo loại tài liệu")
    lines.append("")
    lines += md_table(
        ["Loại", "Số file", "Slot", "Đúng", "Sai", "Trống", "Đã trả lời", "Accuracy", "Coverage", "Đúng/đã trả lời"],
        doc_type_table(rows, file_rows),
    )
    lines.append("")

    lines.append("## Theo định dạng")
    lines.append("")
    fmt_groups = defaultdict(int)
    for fr in file_rows:
        if fr["covered"]:
            fmt_groups[fr["format"]] += 1
    lines += md_table(
        ["Định dạng", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"],
        simple_group_table(
            rows,
            ["PDF", "JPG"],
            lambda r: file_format(r["file"]),
            lambda k: f"{k} ({fmt_groups.get(k, 0)} file)",
        ),
    )
    lines.append("")

    lines.append("## Theo số trang (theo trang của slot trong ground truth)")
    lines.append("")
    page_groups = defaultdict(int)
    for r in rows:
        page_groups[r["gt_page"]] += 1
    lines += md_table(
        ["Trang", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"],
        simple_group_table(
            rows,
            ["1", "2"],
            lambda r: r["gt_page"],
            lambda k: f"Trang {k} ({page_groups.get(k, 0)} slot)",
        ),
    )
    lines.append("")
    lines.append("Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20), sale-contract (12).")
    lines.append("")

    lines.append("## Theo đường gọi")
    lines.append("")
    lines += md_table(
        ["Đường gọi", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"],
        simple_group_table(
            rows,
            ["sync", "async", "unmeasured"],
            lambda r: r["route"],
            lambda k: {
                "sync": "Sync, 1 trang (FORMS)",
                "async": "Async, nhiều trang (FORMS)",
                "unmeasured": "Không rõ đường gọi (raw không ghi route)",
            }.get(k, k),
        ),
    )
    lines.append("")
    lines.append(
        "Ghi chú định tuyến: backend hiện định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38). "
        "Benchmark chia theo số trang, PDF 1 trang gọi sync; dòng \"Sync, 1 trang\" của PDF trong bảng là số liệu của benchmark, "
        "không phải đường đi hiện tại của ứng dụng với PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai."
    )
    lines.append("")

    lines.append("## Theo field")
    lines.append("")
    lines += md_table(["Field", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"], field_table(rows))
    lines.append("")

    lines.append("## Theo feature")
    lines.append("")
    if qref:
        qrow = [
            "QUERIES",
            "đã đo (Task 2)",
            qref["slots"],
            qref["c"],
            qref["w"],
            qref["b"],
            qref["ans"],
            ratio(qref["c"], qref["slots"]),
            ratio(qref["ans"], qref["slots"]),
        ]
    else:
        qrow = ["QUERIES", "chưa có queries-slots.csv", "-", "-", "-", "-", "-", "-", "-"]
    frow = ["FORMS", "đã đo (Task 3)", total_slots, c, w, b, ans, ratio(c, total_slots), ratio(ans, total_slots)]
    lines += md_table(["Feature", "Trạng thái", "Slot", "Đúng", "Sai", "Trống", "Đã trả lời", "Accuracy", "Coverage"], [qrow, frow])
    lines.append("")

    lines.append("## Cặp ghép theo thứ tự (pair_source = order)")
    lines.append("")
    order_rows = [r for r in rows if r.get("pair_source") == "order"]
    exact_n = sum(1 for r in rows if r.get("pair_source") == "exact")
    lines.append(
        f"Tổng {exact_n + len(order_rows)} cặp ghép với slot: {exact_n} cặp khớp chính xác (pair_source = exact), "
        f"{len(order_rows)} cặp ghép theo thứ tự (pair_source = order). "
        f"File ghép đầy đủ: {ctx['pairs_out_label']}. "
        "Mục 7.3 yêu cầu rà tay mọi cặp pair_source = order; bảng dưới liệt kê các cặp đó cùng giá trị ground truth của slot."
    )
    lines.append("")
    if order_rows:
        lines += md_table(
            ["File", "Loại", "Field", "Lần xuất hiện", "Trang", "Key raw", "Value raw", "Value chuẩn hoá", "GT chuẩn hoá", "Nhãn"],
            [
                [
                    r["file"],
                    r["doc_type"],
                    r["field"],
                    r["occurrence_index"],
                    r["page"],
                    r["key_raw"],
                    r["answer_raw"],
                    r["answer_normalized"],
                    r["gt_aligned"],
                    r["label"],
                ]
                for r in order_rows
            ],
        )
    else:
        lines.append("Không có cặp nào phải ghép theo thứ tự.")
    lines.append("")

    lines.append("## unmapped_keys")
    lines.append("")
    unm = ctx["unmapped_rows"]
    if unm:
        lines += md_table(
            [
                "File",
                "Loại",
                "Trang",
                "Block",
                "Key raw",
                "Key chuẩn hoá",
                "Value raw",
                "Key conf",
                "Value conf",
                "Lý do",
                "Field theo bảng",
            ],
            [
                [
                    r["file"],
                    r["doc_type"],
                    r["page"],
                    r["block_id"],
                    r["key_raw"],
                    r["key_normalized"],
                    r["value_raw"],
                    fmt_num(r["key_confidence"]),
                    fmt_num(r["value_confidence"]),
                    r["reason"],
                    r.get("mapped_field", ""),
                ]
                for r in unm
            ],
        )
        lines.append("")
    else:
        lines.append("Không có cặp nào rơi vào unmapped_keys.")
        lines.append("")
    lines.append(
        "Key chuẩn hoá không có trong `benchmark/forms-key-map.csv` ghi lý do key_not_in_map, không bao giờ tính là đúng, "
        "không gán đoán theo tên gần giống. Key map tới field không thuộc loại tài liệu ghi lý do field_not_in_doc_type, "
        "không tính đúng, không tính sai. Cả hai nhóm không vào tử/mẫu accuracy/coverage."
    )
    lines.append("")

    lines.append("## extra_pairs")
    lines.append("")
    ext = ctx["extra_rows"]
    if ext:
        lines += md_table(
            ["File", "Loại", "Field", "Trang", "Block", "Key raw", "Key chuẩn hoá", "Value raw", "Value chuẩn hoá"],
            [
                [
                    r["file"],
                    r["doc_type"],
                    r["field"],
                    r["page"],
                    r["block_id"],
                    r["key_raw"],
                    r["key_normalized"],
                    r["value_raw"],
                    r["value_normalized"],
                ]
                for r in ext
            ],
        )
        lines.append("")
        lines.append(
            "Cặp FORMS dư không còn slot ground truth sau bước ghép mục 7.3; không tính đúng, không vào tử/mẫu accuracy/coverage."
        )
    else:
        lines.append("Không có extra_pairs.")
    lines.append("")

    lines.append("## Lỗi cấu trúc KEY/VALUE")
    lines.append("")
    kwv = [r for r in ctx["structural_rows"] if r["kind"] == "key_without_value"]
    vwk = [r for r in ctx["structural_rows"] if r["kind"] == "value_without_key"]
    lines.append("### KEY không có VALUE")
    lines.append("")
    if kwv:
        lines += md_table(
            ["File", "Trang", "Block", "Key text", "Confidence"],
            [[r["file"], r["page"], r["block_id"], r["text"], fmt_num(r["confidence"])] for r in kwv],
        )
    else:
        lines.append("Không có.")
    lines.append("")
    lines.append("### VALUE không có KEY")
    lines.append("")
    if vwk:
        lines += md_table(
            ["File", "Trang", "Block", "Value text", "Confidence"],
            [[r["file"], r["page"], r["block_id"], r["text"], fmt_num(r["confidence"])] for r in vwk],
        )
    else:
        lines.append("Không có.")
    lines.append("")
    lines.append("Hai nhóm này không tính vào đúng/sai/trống và không vào tử/mẫu accuracy/coverage.")
    lines.append("")

    lines.append("## Slot không chấm được (excluded)")
    lines.append("")
    lines.append("Các dòng `scorable = no` trong gt-aligned.csv: không vào tử/mẫu accuracy/coverage, chỉ liệt kê để đối chiếu.")
    lines.append("")
    lines += md_table(
        ["File", "Loại", "Alias", "Lần xuất hiện", "Field", "Trang", "Ghi chú"],
        [
            [r["file"], r["doc_type"], r["alias"], r["occurrence_index"], r["field"], r["page"], r.get("note", "")]
            for r in ctx["excluded_rows"]
        ],
    )
    lines.append("")

    lines.append("## Confidence")
    lines.append("")
    lines.append(
        "Phạm vi: chỉ slot scorable đã trả lời (nhãn Đúng hoặc Sai) và có confidence khác null; slot Trống không vào mẫu số. "
        "FORMS dùng pair_confidence = min(key_confidence, value_confidence) (mục 7.5); Queries dùng confidence của QUERY_RESULT."
    )
    lines.append("")
    conf_table = []
    for label, formula, key in CONF_ROWS:
        qv = _conf_value(qref["cs"], key) if qref else "-"
        conf_table.append([label, formula, qv, conf_or_na(forms_cs, key)])
    lines += md_table(["Chỉ số", "Công thức", "Queries", "FORMS"], conf_table)
    lines.append("")
    if not conf_enabled:
        lines.append(
            "FORMS: không so sánh được. Kiểm tra schema raw mục 7.5 không đạt nên bước confidence FORMS dừng, "
            "không thay bằng confidence của WORD, không tự tính heuristic. Bằng chứng ở forms-confidence-schema.csv "
            "và forms-confidence-evidence.csv."
        )
        lines.append("")
    lines.append(
        f"Ngưỡng {LOW_CONFIDENCE_THRESHOLD} lấy từ LOW_CONFIDENCE_THRESHOLD (src/backend/handler.py:30) "
        "và docs/architecture/api-contract.md:224. Nhóm rỗng ghi \"-\", không ghi 0."
    )
    if conf_enabled and forms_cs["n"] < 30:
        lines.append("")
        lines.append(f"FORMS: n = {forms_cs['n']} < 30, các tỉ lệ confidence chỉ để tham khảo.")
    lines.append("")
    lines.append(CAVEAT)
    lines.append("")

    lines.append("### Kiểm tra schema confidence FORMS (mục 7.5)")
    lines.append("")
    lines.append(
        f"KEY_VALUE_SET: {schema['total_key']} block KEY, {schema['total_value']} block VALUE trong {len(schema['per_file'])} file raw. "
        f"WORD con của KEY/VALUE: {schema['word_blocks']} block, trong đó {schema['word_with_confidence']} block có Confidence. "
        f"schema_ok: {'có' if conf_enabled else 'không'}."
    )
    lines.append("")
    agg = {}
    for kind in ("KEY", "VALUE", "WORD"):
        a = {"blocks": 0, "ok": 0, "missing": 0, "not_numeric": 0, "out_of_range": 0, "mins": [], "maxs": []}
        for s in schema["per_file"]:
            k = s["kinds"][kind]
            for field in ("blocks", "ok", "missing", "not_numeric", "out_of_range"):
                a[field] += k[field]
            if k["min"] is not None:
                a["mins"].append(k["min"])
            if k["max"] is not None:
                a["maxs"].append(k["max"])
        agg[kind] = a
    schema_table = []
    for kind, label in (("KEY", "KEY"), ("VALUE", "VALUE"), ("WORD", "WORD con của KEY/VALUE")):
        a = agg[kind]
        schema_table.append(
            [
                label,
                a["blocks"],
                a["ok"],
                a["missing"],
                a["not_numeric"],
                a["out_of_range"],
                fmt_num(min(a["mins"]) if a["mins"] else None),
                fmt_num(max(a["maxs"]) if a["maxs"] else None),
            ]
        )
    lines += md_table(
        ["Nhóm block", "Số block", "Confidence hợp lệ (0-100)", "Thiếu Confidence", "Không phải số", "Ngoài 0-100", "Min", "Max"],
        schema_table,
    )
    lines.append("")
    if conf_enabled:
        lines.append(
            "Cả KEY và VALUE đều có Confidence là số trong 0-100: key_confidence = Confidence của block KEY, "
            "value_confidence = Confidence của block VALUE, pair_confidence = min(key_confidence, value_confidence). "
            "Cả ba cột lưu trong forms-slots.csv; key_confidence và value_confidence lưu trong forms-pairs.csv. "
            "WORD có hay không có Confidence không ảnh hưởng bước này."
        )
    else:
        lines.append(
            "Schema raw không đạt yêu cầu mục 7.5 nên bước confidence FORMS dừng; không dùng confidence của WORD thay thế. "
            "Chi tiết từng block vi phạm ở forms-confidence-evidence.csv, tổng hợp theo file ở forms-confidence-schema.csv."
        )
    lines.append("")

    lines.append("## Latency")
    lines.append("")
    lat_rows = []
    for feat, label, g in (
        ("QUERIES", "Sync, 1 trang (Queries)", q_sync),
        ("QUERIES", "Async, nhiều trang (Queries)", q_async),
        ("FORMS", "Sync, 1 trang (FORMS)", forms_sync),
        ("FORMS", "Async, nhiều trang (FORMS)", forms_async),
    ):
        if g is None:
            lat_rows.append([feat, label, "-", "-", "-", "-", "-", "-", "-", "-"])
        else:
            lat_rows.append(
                [
                    feat,
                    label,
                    g["n"],
                    fmt_num(g["mean"]),
                    fmt_num(g["median"]),
                    fmt_num(g["min"]),
                    fmt_num(g["max"]),
                    f"{g['n']}/{g['planned']}",
                    g["when"],
                    g["regions"],
                ]
            )
    lines += md_table(
        ["Feature", "Kịch bản", "n", "Mean (s)", "Median (s)", "Min (s)", "Max (s)", "File có số đo", "Thời điểm đo (UTC)", "Region"],
        lat_rows,
    )
    lines.append("")
    lines.append(
        "Thời gian đo bằng time.perf_counter() chỉ quanh lời gọi API: sync từ trước AnalyzeDocument tới khi nhận đủ response "
        "với FeatureTypes = [\"FORMS\"], không gửi QueriesConfig; async từ trước StartDocumentAnalysis tới khi JobStatus = SUCCEEDED "
        "và lấy đủ mọi trang NextToken của GetDocumentAnalysis. Không tính đọc file, upload S3, tạo SDK client. "
        "Poll async: gọi ngay lần đầu sau khi start, sau đó sleep cố định 1 giây giữa các lần gọi, nên độ phân giải latency async "
        "khoảng 1 giây cộng thời gian gọi API cuối. Mỗi file gọi đúng một lần, không retry; file lỗi đếm riêng và không vào bảng này. "
        "Probe (nếu có) không tính."
    )
    lines.append("")
    q_when_sync = q_sync["when"] if q_sync else "-"
    q_when_async = q_async["when"] if q_async else "-"
    lines.append(
        f"Ghi chú so sánh latency: Queries đo ở Task 2 ({q_when_sync} sync, {q_when_async} async), "
        f"FORMS đo ở Task 3 ({forms_sync['when']} sync, {forms_async['when']} async); cùng 30 file, cùng máy, cùng vùng ghi trong bảng. "
        "Hai feature đo riêng nên khi so sánh trực tiếp phải đọc kèm hai mốc thời điểm đo này (mục 9.1)."
    )
    lines.append("")
    lines.append(
        "Ghi chú định tuyến: backend hiện định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38). "
        "Benchmark chia theo số trang, PDF 1 trang gọi sync; dòng \"Sync, 1 trang\" của PDF trong bảng là số liệu của benchmark, "
        "không phải đường đi hiện tại của ứng dụng với PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai."
    )
    lines.append("")

    lines.append("### Chi tiết async FORMS")
    lines.append("")
    timing_rows = ctx["timing_rows"] or []
    async_t = [r for r in timing_rows if r.get("label", "bench") == "bench" and r.get("route") == "async"]
    if async_t:
        lines += md_table(
            ["File", "JobId", "JobStatus", "Số lần poll", "Thời gian poll (s)", "Trang NextToken", "Số lời gọi API", "Latency (s)"],
            [
                [
                    r.get("file", ""),
                    r.get("job_id", ""),
                    r.get("job_status", ""),
                    r.get("poll_count", ""),
                    fmt_num(float(r["poll_seconds"])) if r.get("poll_seconds") not in (None, "") else "-",
                    r.get("next_token_pages", ""),
                    r.get("api_calls", ""),
                    fmt_num(float(r["latency_seconds"])) if r.get("latency_seconds") not in (None, "") else "-",
                ]
                for r in async_t
            ],
        )
    else:
        lines.append("Chưa có dòng async nào trong forms-timing.csv.")
    lines.append("")

    lines.append("### File lỗi trong lượt đo")
    lines.append("")
    error_rows = [r for r in timing_rows if r.get("status") not in (None, "", "ok")]
    if error_rows:
        lines += md_table(
            ["File", "Bước lỗi", "Mã lỗi", "Thông điệp", "Số lần gọi"],
            [
                [
                    r.get("file", ""),
                    r.get("error_step", ""),
                    r.get("error_code", ""),
                    r.get("error_message", ""),
                    r.get("api_calls", ""),
                ]
                for r in error_rows
            ],
        )
        lines.append("")
        lines.append("File lỗi không retry, không vào bảng latency và mọi mẫu số accuracy/coverage (mục 9.1).")
    else:
        lines.append("Không có file nào lỗi trong lượt đo (forms-timing.csv không có dòng status khác ok).")
    lines.append("")

    lines.append("## Kiểm tra 5 cặp đầu mỗi file")
    lines.append("")
    f5 = ctx["first5_rows"]
    f5_mis = [r for r in f5 if r["status"] != "ok"]
    if f5:
        lines.append(
            f"Kiểm {len(f5)} cặp đầu (tối đa 5 cặp mỗi file, theo thứ tự đọc) với nhãn trong forms-key-map.csv: "
            f"{len(f5) - len(f5_mis)} cặp khớp, {len(f5_mis)} cặp lệch."
        )
        lines.append("")
        lines += md_table(
            ["File", "Vị trí", "Block", "Trang", "Key raw", "Key chuẩn hoá", "Field khớp", "Kết quả"],
            [
                [
                    r["file"],
                    r["position"],
                    r["block_id"],
                    r["page"],
                    r["key_raw"],
                    r["key_normalized"],
                    r["matched_field"],
                    r["status"],
                ]
                for r in f5
            ],
        )
        lines.append("")
        if f5_mis:
            lines.append("Có cặp lệch; đã chạy với --ack-first5-warnings nên các cặp lệch ghi lại ở parse_warnings.")
        else:
            lines.append("Không có cặp nào lệch; parser ghép text key theo thứ tự CHILD khớp nhãn bảng map.")
        lines.append("")
    else:
        lines.append("Không có cặp nào để kiểm.")
        lines.append("")

    lines.append("## parse_warnings")
    lines.append("")
    warns = ctx["warnings"]
    if warns:
        lines += md_table(
            ["File", "Loại", "Block", "Chi tiết"],
            [[w.get("file", ""), w.get("kind", ""), w.get("block_id", ""), w.get("detail", "")] for w in warns],
        )
    else:
        lines.append("Không có cảnh báo nào.")
    lines.append("")
    if ctx["skipped"]:
        lines.append(
            f"Bỏ qua {len(ctx['skipped'])} raw probe (label = probe), không tính vào kết quả: {', '.join(ctx['skipped'])}."
        )
        lines.append("")

    lines.append("## Giới hạn")
    lines.append("")
    lines.append(
        "- 30 mẫu tổng hợp tiếng Anh, một region, một tài khoản; đo qua SDK gọi trực tiếp Textract, không qua API Gateway/Lambda; "
        "latency phụ thuộc mạng client; async poll cố định 1 giây; PDF 1 trang gọi sync khác định tuyến backend."
    )
    lines.append(
        "- Kịch bản lỗi và tải thử nhỏ thuộc Task 2 (Queries), không lặp lại cho FORMS và không gộp vào số liệu FORMS."
    )
    lines.append(
        "- FORMS chỉ trả các cặp KEY-VALUE Textract nhận ra; key ngoài forms-key-map.csv không được tính đúng và không gán đoán "
        "theo tên gần giống (mục 7.2); cặp pair_source = order cần rà tay (mục 7.3)."
    )
    if conf_enabled:
        lines.append(
            "- Confidence FORMS là pair_confidence = min(key_confidence, value_confidence) theo mục 7.5, không phải xác suất đúng."
        )
    else:
        lines.append(
            "- Bước confidence FORMS dừng theo mục 7.5 vì schema raw không đạt; mục Confidence ghi không so sánh được."
        )
    lines.append("")
    return "\n".join(lines)


def run_forms_score(args):
    from aws_common import utc_now_iso

    out_dir = Path(args.out_dir)
    raw_dir = Path(args.raw_dir) if getattr(args, "raw_dir", None) else DEFAULT_FORMS_RAW_DIR
    if not raw_dir.is_dir():
        print(f"Khong thay thu muc raw: {raw_dir}", file=sys.stderr)
        return 1
    plan, gt_rows, _config = build_plan_checked()
    sample_files = {p["file"] for p in plan}
    try:
        check_gt_modes(gt_rows)
    except ScoreError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    scorable = [r for r in gt_rows if r["scorable"] == "yes"]
    excluded = [r for r in gt_rows if r["scorable"] != "yes"]
    if len(gt_rows) != EXPECTED_GT_ROWS or len(scorable) != EXPECTED_SCORABLE or len(excluded) != EXPECTED_EXCLUDED:
        print(
            f"GT lech protocol: {len(gt_rows)} dong, {len(scorable)} scorable, {len(excluded)} excluded "
            f"(can {EXPECTED_GT_ROWS}/{EXPECTED_SCORABLE}/{EXPECTED_EXCLUDED}).",
            file=sys.stderr,
        )
        return 1
    try:
        key_map = load_key_map()
    except KeyMapError as exc:
        print(f"Loi forms-key-map.csv: {exc}", file=sys.stderr)
        return 1
    try:
        raw_by_sample, errored, skipped = resolve_forms_raws(raw_dir, args.raw_map, sample_files)
    except ScoreError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    missing = sorted(sample_files - set(raw_by_sample) - set(errored))
    if missing and not args.allow_partial:
        print(f"Thieu raw cho {len(missing)}/{len(sample_files)} file: {', '.join(missing)}", file=sys.stderr)
        print("Chay benchmark/run_forms.py truoc, hoac dung --allow-partial de kiem thu mot phan.", file=sys.stderr)
        return 1
    if not raw_by_sample:
        print("Khong co raw FORMS nao de cham.", file=sys.stderr)
        return 1

    timing_rows = load_timing(out_dir, csv_name=FORMS_TIMING_CSV)
    result = build_forms_rows(plan, gt_rows, raw_by_sample, errored, timing_rows, key_map)
    first5_rows = result["first5_rows"]
    mismatches = [r for r in first5_rows if r["status"] != "ok"]
    warnings = result["warnings"]
    out_dir.mkdir(parents=True, exist_ok=True)
    if mismatches and not getattr(args, "ack_first5_warnings", False):
        write_csv_rows(first5_rows, FIRST5_COLUMNS, out_dir / "forms-first5-check.csv")
        print(
            f"Kiem 5 cap dau: {len(mismatches)}/{len(first5_rows)} cap khong khop forms-key-map.csv; dung theo muc 7.1.",
            file=sys.stderr,
        )
        for r in mismatches[:20]:
            print(f"  {r['file']} cap {r['position']}: key {r['key_raw']!r} -> {r['key_normalized']!r}", file=sys.stderr)
        print(
            f"Da ghi {out_dir / 'forms-first5-check.csv'}. Ra soat parser; neu da xac nhan dung, chay lai voi --ack-first5-warnings.",
            file=sys.stderr,
        )
        return 2
    for r in mismatches:
        warnings.append(
            {
                "file": r["file"],
                "kind": "first5_key_mismatch",
                "block_id": r["block_id"],
                "detail": f"Cặp {r['position']}: key {r['key_raw']!r} (chuẩn hoá {r['key_normalized']!r}) "
                "không khớp nhãn trong forms-key-map.csv.",
            }
        )

    pairs_out = Path(args.pairs_out) if getattr(args, "pairs_out", None) else DEFAULT_PAIRS_OUT
    pairs_out.parent.mkdir(parents=True, exist_ok=True)
    write_csv_rows(result["slot_rows"], FORMS_SLOT_COLUMNS, out_dir / "forms-slots.csv")
    write_csv_rows(result["pair_rows"], PAIRS_COLUMNS, pairs_out)
    write_csv_rows(result["extra_rows"], EXTRA_COLUMNS, out_dir / "forms-extra-pairs.csv")
    write_csv_rows(result["unmapped_rows"], UNMAPPED_COLUMNS, out_dir / "forms-unmapped-keys.csv")
    write_csv_rows(result["structural_rows"], STRUCTURAL_COLUMNS, out_dir / "forms-structural-errors.csv")
    write_csv_rows(first5_rows, FIRST5_COLUMNS, out_dir / "forms-first5-check.csv")
    write_csv_rows(result["conf_schema_rows"], CONF_SCHEMA_COLUMNS, out_dir / "forms-confidence-schema.csv")
    write_csv_rows(result["conf_evidence_rows"], CONF_EVIDENCE_COLUMNS, out_dir / "forms-confidence-evidence.csv")
    write_csv_rows(result["excluded_rows"], EXCLUDED_COLUMNS, out_dir / "forms-excluded.csv")

    slot_rows = result["slot_rows"]
    forms_cs = confidence_stats(
        [{"label": r["label"], "confidence": r["pair_confidence"]} for r in slot_rows],
        LOW_CONFIDENCE_THRESHOLD,
    )
    ctx = {
        "slot_rows": slot_rows,
        "file_rows": result["file_rows"],
        "excluded_rows": result["excluded_rows"],
        "warnings": warnings,
        "first5_rows": first5_rows,
        "pair_rows": result["pair_rows"],
        "extra_rows": result["extra_rows"],
        "unmapped_rows": result["unmapped_rows"],
        "structural_rows": result["structural_rows"],
        "schema_all": result["schema_all"],
        "conf_enabled": result["conf_enabled"],
        "forms_cs": forms_cs,
        "timing_rows": timing_rows,
        "queries_ref": load_queries_reference(out_dir),
        "partial": len(raw_by_sample) < len(sample_files),
        "covered_files": len(raw_by_sample),
        "planned_files": len(sample_files),
        "planned_slots": len(scorable),
        "raw_names": sorted(raw_by_sample),
        "scored_at": utc_now_iso(),
        "skipped": skipped,
        "pairs_out_label": _rel(pairs_out),
    }
    report = render_forms_report(ctx)
    (out_dir / "forms-summary.md").write_text(report + "\n", encoding="utf-8")
    print(report)
    return 0
