"""Cham diem Queries tu raw JSON cua Textract (offline, khong goi AWS).

Doc raw theo protocol muc 6.1 (queries_extract.py), cham theo gt-aligned.csv,
xuat: queries-slots.csv, queries-excluded.csv, queries-summary.md.

Mac dinh doi du raw cua ca 30 file trong evidence/w4/sv1/raw/queries. Khi
kiem thu mot phan (vi du raw tuan 2), dung --allow-partial --raw-map; ket qua
khi do ghi ro la BAN KIEM THU MOT PHAN, khong phai ket qua benchmark.
"""
import argparse
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from align_ground_truth import COMPARISON_MODE, ROOT, md_cell, normalize  # noqa: E402
from bench_plan import (  # noqa: E402
    DOC_TYPE_ORDER,
    build_plan_checked,
    file_format,
    load_gt_rows,
)
from queries_extract import (  # noqa: E402
    classify,
    confidence_stats,
    extract_queries,
    norm_alias,
)

REQUIRED_LINE = "320 slot cấu hình, 1 excluded, 319 chấm được"
LOW_CONFIDENCE_THRESHOLD = 80
CAVEAT = (
    "Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. "
    "Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế."
)
DEFAULT_RAW_DIR = ROOT / "evidence" / "w4" / "sv1" / "raw" / "queries"
DEFAULT_OUT_DIR = ROOT / "benchmark" / "results"
TIMING_CSV_NAME = "queries-timing.csv"
SLOT_COLUMNS = [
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
    "confidence",
    "page",
    "query_block_id",
    "result_block_id",
    "label",
    "route",
    "latency_seconds",
    "raw_file",
]
EXCLUDED_COLUMNS = ["file", "doc_type", "alias", "occurrence_index", "field", "page", "note", "raw_file"]


class ScoreError(Exception):
    pass


def fmt_pct(num, den):
    if den == 0:
        return "-"
    return f"{num / den * 100:.1f}%"


def ratio(num, den):
    return f"{num}/{den} ({fmt_pct(num, den)})"


def fmt_num(value, digits=2):
    if value is None:
        return "-"
    return f"{value:.{digits}f}"


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(md_cell(c) for c in row) + " |")
    return lines


def read_csv_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv_rows(rows, columns, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({c: ("" if row.get(c) is None else row.get(c)) for c in columns})


def load_raw_doc(path):
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    if isinstance(doc, dict) and "response" in doc:
        meta = doc.get("metadata") or {}
        response = doc.get("response") or {}
    else:
        meta, response = {}, doc
    if not isinstance(response, dict) or not isinstance(response.get("Blocks"), list):
        raise ScoreError(f"{path.name}: raw khong co response.Blocks")
    job_status = response.get("JobStatus")
    if job_status and job_status != "SUCCEEDED":
        raise ScoreError(f"{path.name}: JobStatus = {job_status}, khong cham raw nay")
    return meta, response["Blocks"]


def resolve_raw_map(raw_dir, raw_map_path, sample_files, feature="QUERIES"):
    """Tra ve {sample_file: Path}, warnings, so raw bi bo qua."""
    mapping_override = {}
    if raw_map_path:
        with open(raw_map_path, encoding="utf-8") as fh:
            mapping_override = json.load(fh)
    raw_files = sorted(Path(raw_dir).glob("*.json"))
    by_sample = {}
    skipped = []
    for path in raw_files:
        meta, blocks = load_raw_doc(path)
        if meta.get("label") == "probe":
            skipped.append(path.name)
            continue
        if meta.get("feature") not in (None, feature):
            raise ScoreError(f"{path.name}: feature = {meta.get('feature')}, khong phai {feature}")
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
        if target in by_sample:
            raise ScoreError(f"file {target} co hai raw: {by_sample[target].name} va {path.name}")
        by_sample[target] = (path, meta, blocks)
    return by_sample, skipped


def check_gt_modes(gt_rows):
    errors = []
    for row in gt_rows:
        if row["scorable"] != "yes":
            continue
        expected = COMPARISON_MODE.get(row["field"])
        if expected != row["comparison_mode"]:
            errors.append(f"{row['file']} {row['alias']}: gt mode {row['comparison_mode']} != COMPARISON_MODE {expected}")
    if errors:
        raise ScoreError("comparison_mode lech config: " + "; ".join(errors[:5]))


def load_timing(out_dir, csv_name=TIMING_CSV_NAME):
    path = Path(out_dir) / csv_name
    if not path.is_file():
        return None
    return read_csv_rows(path)


def build_slot_rows(plan, gt_rows, raw_by_sample, timing_rows):
    plan_by_file = {p["file"]: p for p in plan}
    timing_by_file = {}
    if timing_rows is not None:
        for row in timing_rows:
            if row.get("label", "bench") == "bench":
                timing_by_file[row["file"]] = row
    gt_by_file = defaultdict(list)
    for row in gt_rows:
        gt_by_file[row["file"]].append(row)

    slot_rows, excluded_rows, warnings, stats_by_file, file_rows = [], [], [], {}, []
    for item in plan:
        name = item["file"]
        if name not in raw_by_sample:
            continue
        path, meta, blocks = raw_by_sample[name]
        expected = {norm_alias(r["alias"]) for r in gt_by_file[name]}
        answers, file_warnings, stats = extract_queries(blocks, file_label=name, expected_aliases=expected)
        warnings.extend(file_warnings)
        stats_by_file[name] = stats

        trow = timing_by_file.get(name)
        meta_ok = meta.get("status") in (None, "ok")
        route = (trow or {}).get("route") or meta.get("route")
        if route not in ("sync", "async"):
            route = "unmeasured"  # raw kiểu cũ (tuần 2) không ghi route; không tự đoán sync/async
        latency = None
        started_at = finished_at = region = None
        timing_status = None
        if trow is not None:
            timing_status = trow.get("status")
            if timing_status == "ok" and trow.get("latency_seconds") not in (None, ""):
                latency = float(trow["latency_seconds"])
        elif meta_ok and meta.get("latency_seconds") is not None:
            latency = float(meta["latency_seconds"])
        started_at = (trow or {}).get("started_at") or meta.get("started_at")
        finished_at = (trow or {}).get("finished_at") or meta.get("finished_at")
        region = (trow or {}).get("region") or meta.get("region")
        file_rows.append(
            {
                "file": name,
                "route": route,
                "pages": item["pages"],
                "format": item["format"],
                "doc_type": item["doc_type"],
                "latency_seconds": latency,
                "started_at": started_at,
                "finished_at": finished_at,
                "region": region,
                "status": timing_status or meta.get("status") or "ok",
                "raw_file": path.name,
                "covered": True,
            }
        )

        for row in gt_by_file[name]:
            if row["scorable"] != "yes":
                excluded_rows.append(
                    {
                        "file": name,
                        "doc_type": row["doc_type"],
                        "alias": row["alias"],
                        "occurrence_index": row["occurrence_index"],
                        "field": row["field"],
                        "page": row["page"],
                        "note": row["note"],
                        "raw_file": path.name,
                    }
                )
                continue
            rec = answers.get(norm_alias(row["alias"]))
            if rec is None:
                rec = {
                    "answer_raw": "",
                    "answer_normalized": "",
                    "confidence": None,
                    "page": "",
                    "query_block_id": "",
                    "result_block_id": "",
                }
            label = classify(rec["answer_normalized"], row["gt_normalized"], row["comparison_mode"])
            slot_rows.append(
                {
                    "file": name,
                    "doc_type": row["doc_type"],
                    "alias": row["alias"],
                    "occurrence_index": row["occurrence_index"],
                    "field": row["field"],
                    "gt_page": row["page"],
                    "gt_aligned": row["gt_normalized"],
                    "comparison_mode": row["comparison_mode"],
                    "answer_raw": rec["answer_raw"],
                    "answer_normalized": rec["answer_normalized"],
                    "confidence": rec["confidence"],
                    "page": rec["page"],
                    "query_block_id": rec["query_block_id"],
                    "result_block_id": rec["result_block_id"],
                    "label": label,
                    "route": route,
                    "latency_seconds": latency,
                    "raw_file": path.name,
                }
            )
    # Giu thu tu plan cho file_rows (plan da sap xep theo ten file).
    covered = {r["file"] for r in file_rows}
    for item in plan:
        if item["file"] not in covered:
            file_rows.append(
                {
                    "file": item["file"],
                    "route": item["route"],
                    "pages": item["pages"],
                    "format": item["format"],
                    "doc_type": item["doc_type"],
                    "latency_seconds": None,
                    "started_at": None,
                    "finished_at": None,
                    "region": None,
                    "status": "missing",
                    "raw_file": "",
                    "covered": False,
                }
            )
    file_rows.sort(key=lambda r: r["file"])
    return slot_rows, excluded_rows, warnings, stats_by_file, file_rows


def count_labels(rows):
    c = sum(1 for r in rows if r["label"] == "correct")
    w = sum(1 for r in rows if r["label"] == "wrong")
    b = sum(1 for r in rows if r["label"] == "blank")
    return c, w, b


def group_rows(rows, key_fn):
    groups = defaultdict(list)
    for r in rows:
        groups[key_fn(r)].append(r)
    return groups


def doc_type_table(rows, file_rows):
    groups = group_rows(rows, lambda r: r["doc_type"])
    files_by_type = defaultdict(set)
    for fr in file_rows:
        if fr["covered"]:
            files_by_type[fr["doc_type"]].add(fr["file"])
    table = []
    for dt in DOC_TYPE_ORDER:
        g = groups.get(dt, [])
        c, w, b = count_labels(g)
        ans = c + w
        table.append(
            [
                dt,
                len(files_by_type.get(dt, set())),
                len(g),
                c,
                w,
                b,
                ans,
                ratio(c, len(g)),
                ratio(ans, len(g)),
                ratio(c, ans),
            ]
        )
    c, w, b = count_labels(rows)
    ans = c + w
    table.append(
        [
            "**Tổng**",
            len([f for f in file_rows if f["covered"]]),
            len(rows),
            c,
            w,
            b,
            ans,
            ratio(c, len(rows)),
            ratio(ans, len(rows)),
            ratio(c, ans),
        ]
    )
    return table


def simple_group_table(rows, keys, key_fn, label_fn=None):
    groups = group_rows(rows, key_fn)
    table = []
    for key in keys:
        g = groups.get(key, [])
        c, w, b = count_labels(g)
        ans = c + w
        label = label_fn(key) if label_fn else key
        table.append([label, len(g), c, w, b, ratio(c, len(g)), ratio(ans, len(g))])
    return table


def field_table(rows):
    groups = group_rows(rows, lambda r: r["field"])
    table = []
    for field in sorted(groups):
        g = groups[field]
        c, w, b = count_labels(g)
        ans = c + w
        table.append([field, len(g), c, w, b, ratio(c, len(g)), ratio(ans, len(g))])
    return table


def latency_group(file_rows, route):
    planned = [f for f in file_rows if f["route"] == route]
    timed = [f for f in planned if f["covered"] and f["latency_seconds"] is not None]
    values = [f["latency_seconds"] for f in timed]
    starts = [f["started_at"] for f in timed if f["started_at"]]
    ends = [f["finished_at"] for f in timed if f["finished_at"]]
    regions = sorted({f["region"] for f in timed if f["region"]})
    return {
        "planned": len(planned),
        "n": len(values),
        "mean": statistics.mean(values) if values else None,
        "median": statistics.median(values) if values else None,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "when": f"{min(starts)} .. {max(ends)}" if starts and ends else "-",
        "regions": ", ".join(regions) if regions else "-",
    }


def render_report(ctx):
    rows = ctx["slot_rows"]
    file_rows = ctx["file_rows"]
    total_slots = len(rows)
    c, w, b = count_labels(rows)
    ans = c + w
    lines = []
    lines.append("# Kết quả đo Queries (Task 2, Tuần 4)")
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
    lines.append("## Tổng quan")
    lines.append("")
    lines.append(f"- Accuracy: {ratio(c, total_slots)}")
    lines.append(f"- Coverage: {ratio(ans, total_slots)}")
    lines.append(f"- Đúng/đã trả lời: {ratio(c, ans)}")
    lines.append(f"- Đúng {c}, Sai {w}, Trống {b} trên {total_slots} slot chấm được.")
    lines.append("")
    lines.append("Accuracy = đúng / slot chấm được; Coverage = đã trả lời / slot chấm được; "
                 "Đúng/đã trả lời = đúng / (đúng + sai); Trống = không có đáp án. "
                 "Phần trăm 1 chữ số thập phân, luôn kèm tử/mẫu.")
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
    lines += md_table(
        ["Định dạng", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"],
        simple_group_table(rows, ["PDF", "JPG"], lambda r: file_format(r["file"]),
                           lambda k: "PDF (21 file)" if k == "PDF" else "JPG (9 file)"),
    )
    lines.append("")
    lines.append("## Theo số trang (theo trang của slot trong ground truth)")
    lines.append("")
    lines += md_table(
        ["Trang", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"],
        simple_group_table(rows, ["1", "2"], lambda r: r["gt_page"],
                           lambda k: "Trang 1 (266 slot)" if k == "1" else "Trang 2 (53 slot)"),
    )
    lines.append("")
    lines.append("Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20), sale-contract (12).")
    lines.append("")
    lines.append("## Theo đường gọi")
    lines.append("")
    sync_rows = [r for r in rows if r["route"] == "sync"]
    async_rows = [r for r in rows if r["route"] == "async"]
    other_rows = [r for r in rows if r["route"] not in ("sync", "async")]
    route_table = []
    route_groups = [("Sync, 1 trang (Queries)", sync_rows), ("Async, nhiều trang (Queries)", async_rows)]
    if other_rows:
        route_groups.append(("Không rõ đường gọi (raw không ghi route)", other_rows))
    for label, g in route_groups:
        gc, gw, gb = count_labels(g)
        ga = gc + gw
        route_table.append([label, len(g), gc, gw, gb, ratio(gc, len(g)), ratio(ga, len(g))])
    lines += md_table(["Kịch bản", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"], route_table)
    lines.append("")
    lines.append("Ghi chú định tuyến: backend hiện định tuyến mọi PDF sang async "
                 "(MODE_BY_TYPE, src/backend/handler.py:38). Benchmark chia theo số trang, "
                 "PDF 1 trang gọi sync; dòng \"Sync, 1 trang (Queries)\" là số liệu benchmark, "
                 "không phải đường đi hiện tại của ứng dụng với PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai.")
    lines.append("")
    lines.append("## Theo field")
    lines.append("")
    lines += md_table(["Field", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"], field_table(rows))
    lines.append("")
    lines.append("## Slot không chấm được (excluded)")
    lines.append("")
    ex = ctx["excluded_rows"]
    if ex:
        lines += md_table(
            ["File", "Alias", "Lần xuất hiện", "Field", "Trang", "Lý do"],
            [[r["file"], r["alias"], r["occurrence_index"], r["field"], r["page"], r["note"]] for r in ex],
        )
        lines.append("")
        lines.append(f"{len(ex)} slot excluded, không nằm trong correct/wrong/blank và không nằm trong 319.")
    else:
        lines.append("Không có slot excluded trong phần đã chấm.")
    lines.append("")
    lines.append("## Theo feature")
    lines.append("")
    feat_table = [
        ["QUERIES", "đã đo", len(rows), c, w, b, ratio(c, len(rows)), ratio(ans, len(rows))],
        ["FORMS", "chưa đo (Task 3)", "-", "-", "-", "-", "-", "-"],
    ]
    lines += md_table(["Feature", "Trạng thái", "Slot", "Đúng", "Sai", "Trống", "Accuracy", "Coverage"], feat_table)
    lines.append("")
    lines.append("FORMS: không so sánh được ngay lúc này vì Task 3 chưa đo; bảng so sánh Queries với FORMS "
                 "điền ở Task 3, không đoán số.")
    lines.append("")

    # Confidence
    cs = confidence_stats(rows, LOW_CONFIDENCE_THRESHOLD)
    lines.append("## Confidence")
    lines.append("")
    lines.append("Phạm vi: slot đã trả lời và đã chấm có confidence khác null; "
                 "slot Trống không có confidence và không tính vào đây.")
    lines.append("")
    if cs["n"] == 0:
        lines.append("Không có slot nào có confidence; các chỉ số là \"-\".")
        lines.append("")
    conf_table = [
        ["n (slot có confidence)", str(cs["n"])],
        ["Slot đã trả lời nhưng thiếu confidence", str(cs["answered_without_confidence"])],
        ["Mean confidence nhóm Đúng", f"{fmt_num(cs['mean_correct'])} (n = {cs['n_correct']})"],
        ["Median confidence nhóm Đúng", f"{fmt_num(cs['median_correct'])} (n = {cs['n_correct']})"],
        ["Mean confidence nhóm Sai", f"{fmt_num(cs['mean_wrong'])} (n = {cs['n_wrong']})"],
        ["Median confidence nhóm Sai", f"{fmt_num(cs['median_wrong'])} (n = {cs['n_wrong']})"],
        [f"false_high_rate (Sai có confidence ≥ {LOW_CONFIDENCE_THRESHOLD} / tổng Sai đã trả lời)",
         ratio(cs["false_high_num"], cs["false_high_den"])],
        [f"missed_low_rate (Đúng có confidence < {LOW_CONFIDENCE_THRESHOLD} / tổng Đúng đã trả lời)",
         ratio(cs["missed_low_num"], cs["missed_low_den"])],
        ["Mean confidence mọi slot đã trả lời", f"{fmt_num(cs['mean_all'])} (n = {cs['n']})"],
        ["Median confidence mọi slot đã trả lời", f"{fmt_num(cs['median_all'])} (n = {cs['n']})"],
        ["Min confidence", fmt_num(cs["min_all"])],
        ["Max confidence", fmt_num(cs["max_all"])],
    ]
    lines += md_table(["Chỉ số", "Giá trị"], conf_table)
    lines.append("")
    lines.append(f"Ngưỡng {LOW_CONFIDENCE_THRESHOLD} lấy từ LOW_CONFIDENCE_THRESHOLD (src/backend/handler.py:30) "
                 "và docs/architecture/api-contract.md:224. Nhóm rỗng ghi \"-\", không ghi 0.")
    if cs["n"] < 30:
        lines.append("")
        lines.append(f"n = {cs['n']} < 30, các tỉ lệ confidence ở trên chỉ để tham khảo.")
    lines.append("")
    lines.append(CAVEAT)
    lines.append("")

    # Latency
    lines.append("## Latency")
    lines.append("")
    lat_rows = []
    for label, route in (("Sync, 1 trang (Queries)", "sync"), ("Async, nhiều trang (Queries)", "async")):
        g = latency_group(file_rows, route)
        lat_rows.append(
            [
                "QUERIES",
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
    lat_rows.append(["FORMS", "Sync, 1 trang (FORMS)", "-", "-", "-", "-", "-", "-", "-", "-"])
    lat_rows.append(["FORMS", "Async, nhiều trang (FORMS)", "-", "-", "-", "-", "-", "-", "-", "-"])
    lines += md_table(
        ["Feature", "Kịch bản", "n", "Mean (s)", "Median (s)", "Min (s)", "Max (s)", "File có số đo",
         "Thời điểm đo (UTC)", "Region"],
        lat_rows,
    )
    lines.append("")
    lines.append("Thời gian đo bằng time.perf_counter() chỉ quanh lời gọi API: sync từ trước AnalyzeDocument "
                 "tới khi nhận đủ response; async từ trước StartDocumentAnalysis tới khi JobStatus = SUCCEEDED "
                 "và lấy đủ mọi trang NextToken. Không tính đọc file, upload S3, tạo SDK client, thời gian chờ "
                 "mạng phía client. Async poll cách nhau cố định 1 giây nên độ phân giải latency async là 1 giây. "
                 "Mỗi file gọi đúng một lần, không retry; file lỗi đếm riêng và không vào bảng này. "
                 "Probe (nếu có) không tính.")
    lines.append("")
    lines.append("Ghi chú định tuyến: backend định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38); "
                 "số liệu trên chia theo số trang, không theo đường đi của ứng dụng.")
    lines.append("")

    # Errors from timing
    lines.append("### File lỗi trong lượt đo")
    lines.append("")
    timing_rows = ctx["timing_rows"]
    if timing_rows is None:
        lines.append(f"Chưa có {TIMING_CSV_NAME}; chưa đo trên AWS.")
    else:
        errs = [r for r in timing_rows if r.get("label", "bench") == "bench" and r.get("status") != "ok"]
        if errs:
            lines += md_table(
                ["File", "Bước lỗi", "Mã lỗi", "Thông điệp", "Số lần gọi"],
                [[r.get("file", ""), r.get("error_step", ""), r.get("error_code", ""),
                  r.get("error_message", ""), r.get("api_calls", "")] for r in errs],
            )
            lines.append("")
            lines.append("File lỗi bị loại khỏi bảng latency và mọi mẫu số accuracy/coverage; không gọi lại.")
        else:
            lines.append("Không có file lỗi trong lượt đo.")
    lines.append("")

    # Error scenarios
    lines.append("## Kịch bản lỗi")
    lines.append("")
    sc_path = ctx["out_dir"] / "queries-error-scenarios.csv"
    if sc_path.is_file():
        sc_rows = read_csv_rows(sc_path)
        if sc_rows:
            lines += md_table(
                ["Kịch bản", "File đầu vào", "API", "Mã lỗi", "HTTP", "Thông điệp", "Số lần gọi", "Kết quả"],
                [[r.get("scenario", ""), r.get("input_file", ""), r.get("api", ""), r.get("error_code", ""),
                  r.get("error_http_status", ""), r.get("error_message", ""), r.get("calls", ""),
                  r.get("outcome", "")] for r in sc_rows],
            )
            lines.append("")
            lines.append("File đầu vào kịch bản lỗi tạo ngoài samples/; không tính vào 30 file, latency hay "
                         "accuracy/coverage. Mỗi kịch bản gọi một lần, không retry.")
    else:
        lines.append("Chưa chạy kịch bản lỗi (chưa có queries-error-scenarios.csv).")
    lines.append("")

    # Load test
    lines.append("## Tải thử nhỏ")
    lines.append("")
    lt_path = ctx["out_dir"] / "queries-load-test.csv"
    sum_path = ctx["out_dir"] / "queries-load-test-summary.json"
    if lt_path.is_file():
        lt_rows = read_csv_rows(lt_path)
        if sum_path.is_file():
            with open(sum_path, encoding="utf-8") as fh:
                summary = json.load(fh)
            lines.append(
                f"Một vòng, {summary.get('request_count', '-')} request đồng thời (concurrency "
                f"{summary.get('concurrency', '-')}), region {summary.get('region', '-')}, "
                f"wall time {fmt_num(summary.get('wall_seconds'))} s, thành công {summary.get('ok_count', '-')}, "
                f"lỗi {summary.get('error_count', '-')}, throttle {summary.get('throttled_count', '-')}, "
                f"lý do dừng: {summary.get('stop_reason', '-')}."
            )
            lines.append("")
        lines += md_table(
            ["STT", "File", "Latency (s)", "Trạng thái", "Mã lỗi", "Thông điệp"],
            [[r.get("request_index", ""), r.get("file", ""), fmt_num(float(r["latency_seconds"]))
              if r.get("latency_seconds") not in (None, "") else "-", r.get("status", ""),
              r.get("error_code", ""), r.get("error_message", "")] for r in lt_rows],
        )
        lines.append("")
        lines.append("Tải thử chỉ mô tả một vòng nhỏ, không ngoại suy, không dùng làm số liệu benchmark chính. "
                     "Gặp ThrottlingException/HTTP 429 là dừng ngay, không retry.")
    else:
        lines.append("Chưa chạy tải thử nhỏ (chưa có queries-load-test.csv).")
    lines.append("")

    # Warnings
    lines.append("## parse_warnings")
    lines.append("")
    if ctx["warnings"]:
        lines += md_table(
            ["File", "Loại", "Block", "Chi tiết"],
            [[wv["file"], wv["kind"], wv["block_id"], wv["detail"]] for wv in ctx["warnings"]],
        )
    else:
        lines.append("Không có parse_warnings.")
    lines.append("")
    if ctx["skipped"]:
        lines.append(f"Raw bị bỏ qua vì là probe: {', '.join(ctx['skipped'])}.")
        lines.append("")
    lines.append("## Giới hạn")
    lines.append("")
    lines.append("30 mẫu tổng hợp tiếng Anh, một region, một tài khoản; đo qua SDK gọi trực tiếp Textract "
                 "(không qua API Gateway/Lambda); latency phụ thuộc mạng client; async poll 1 giây; "
                 "PDF 1 trang gọi sync khác định tuyến backend; confidence của FORMS chưa đo.")
    lines.append("")
    return lines


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Cham diem Textract tu raw (offline): Queries hoac FORMS.")
    parser.add_argument("--feature", choices=["queries", "forms"], default="queries")
    parser.add_argument("--raw-dir", default=None, help="Mac dinh: evidence/w4/sv1/raw/<feature>")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    parser.add_argument("--raw-map", default=None, help="JSON {ten_file_raw: ten_file_mau}")
    parser.add_argument("--allow-partial", action="store_true", help="Cham mot phan (kiem thu), khong du 30 file")
    parser.add_argument("--pairs-out", default=None, help="FORMS: file ghep cap (mac dinh benchmark/forms-pairs.csv)")
    parser.add_argument("--ack-first5-warnings", action="store_true",
                        help="FORMS: van cham tiep khi kiem 5 cap dau lech forms-key-map.csv")
    args = parser.parse_args(argv)

    if args.feature == "forms":
        import forms_score

        return forms_score.run_forms_score(args)
    if args.raw_dir is None:
        args.raw_dir = str(DEFAULT_RAW_DIR)
    return _run_queries_score(args)


def _run_queries_score(args):
    from aws_common import utc_now_iso  # chi dung ham thoi gian, khong goi AWS

    out_dir = Path(args.out_dir)
    raw_dir = Path(args.raw_dir)
    if not raw_dir.is_dir():
        print(f"Khong thay thu muc raw: {raw_dir}", file=sys.stderr)
        return 1
    plan, gt_rows, _config = build_plan_checked()
    sample_files = {p["file"] for p in plan}
    check_gt_modes(gt_rows)
    scorable = [r for r in gt_rows if r["scorable"] == "yes"]
    excluded = [r for r in gt_rows if r["scorable"] != "yes"]
    if len(gt_rows) != 320 or len(scorable) != 319 or len(excluded) != 1:
        print(f"GT lech protocol: {len(gt_rows)} dong, {len(scorable)} scorable, {len(excluded)} excluded", file=sys.stderr)
        return 1

    try:
        raw_by_sample, skipped = resolve_raw_map(raw_dir, args.raw_map, sample_files)
    except ScoreError as exc:
        print(f"Loi raw: {exc}", file=sys.stderr)
        return 1
    missing = sorted(sample_files - set(raw_by_sample))
    if missing and not args.allow_partial:
        print(f"Thieu raw cho {len(missing)}/{len(sample_files)} file: {', '.join(missing)}", file=sys.stderr)
        print("Chay benchmark/run_queries.py truoc, hoac dung --allow-partial de kiem thu mot phan.", file=sys.stderr)
        return 1
    if not raw_by_sample:
        print("Khong co raw nao de cham.", file=sys.stderr)
        return 1

    timing_rows = load_timing(out_dir)
    slot_rows, excluded_rows, warnings, stats_by_file, file_rows = build_slot_rows(
        plan, gt_rows, raw_by_sample, timing_rows
    )
    partial = bool(missing)
    ctx = {
        "slot_rows": slot_rows,
        "excluded_rows": excluded_rows,
        "warnings": warnings,
        "file_rows": file_rows,
        "timing_rows": timing_rows,
        "partial": partial,
        "covered_files": len(raw_by_sample),
        "planned_files": len(plan),
        "planned_slots": len(scorable),
        "raw_names": [raw_by_sample[f][0].name for f in sorted(raw_by_sample)],
        "scored_at": utc_now_iso(),
        "out_dir": out_dir,
        "skipped": skipped,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv_rows(slot_rows, SLOT_COLUMNS, out_dir / "queries-slots.csv")
    write_csv_rows(excluded_rows, EXCLUDED_COLUMNS, out_dir / "queries-excluded.csv")
    report = render_report(ctx)
    (out_dir / "queries-summary.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
