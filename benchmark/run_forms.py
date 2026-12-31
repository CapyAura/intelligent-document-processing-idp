"""Do FORMS tren AWS (Task 3, Tuan 4): 30 file, moi file goi dung mot lan, khong retry.

Sync (AnalyzeDocument, FeatureTypes ["FORMS"]) cho 20 file 1 trang (168 slot);
async (StartDocumentAnalysis, FeatureTypes ["FORMS"], khong QueriesConfig) cho
10 file nhieu trang (151 slot). Raw luu local + S3; metadata kem trong file raw.
Preflight STS/S3 chay truoc moi loi goi Textract.

    python benchmark/run_forms.py --dry-run
    python benchmark/run_forms.py --region us-east-1
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aws_common  # noqa: E402
from aws_common import (  # noqa: E402
    PreflightError,
    eprint,
    error_fields,
    is_auth_error,
    is_throttle,
    preflight,
    utc_now_iso,
)
from bench_plan import (  # noqa: E402
    EXPECTED_FILES,
    PlanError,
    ROOT,
    build_plan_checked,
)
from run_queries import (  # noqa: E402
    CONTENT_TYPES,
    DEFAULT_ASYNC_TIMEOUT,
    DEFAULT_POLL_INTERVAL,
    error_result,
    read_timing,
    run_one,
    upload_file,
    write_json,
)

FEATURE = "FORMS"
TIMING_COLUMNS = [
    "file", "doc_type", "route", "pages", "feature", "region", "label",
    "started_at", "finished_at", "t_start", "t_end", "latency_seconds", "status",
    "api_calls", "error_step", "error_code", "error_http_status", "error_message",
    "job_id", "job_status", "poll_count", "poll_seconds", "next_token_pages",
    "raw_local", "raw_s3_key",
]
BENCH_RAW_DIR = ROOT / "evidence" / "w4" / "sv1" / "raw" / "forms"
BENCH_TIMING_CSV = ROOT / "benchmark" / "results" / "forms-timing.csv"
BENCH_RAW_S3_PREFIX = "benchmark/raw/forms"
BENCH_INPUT_PREFIX = "benchmark/inputs/forms"
PROBE_RAW_DIR = ROOT / "evidence" / "w4" / "sv1" / "probe" / "forms"
PROBE_TIMING_CSV = ROOT / "benchmark" / "results" / "probes" / "forms-timing.csv"
PROBE_RAW_S3_PREFIX = "benchmark/probes/raw/forms"
PROBE_INPUT_PREFIX = "benchmark/probes/inputs/forms"


def label_paths(label):
    if label == "probe":
        return PROBE_RAW_DIR, PROBE_TIMING_CSV, PROBE_RAW_S3_PREFIX, PROBE_INPUT_PREFIX
    return BENCH_RAW_DIR, BENCH_TIMING_CSV, BENCH_RAW_S3_PREFIX, BENCH_INPUT_PREFIX


def append_timing(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.is_file() and path.stat().st_size > 0
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=TIMING_COLUMNS)
        if not exists:
            writer.writeheader()
        writer.writerow({c: ("" if row.get(c) is None else row.get(c)) for c in TIMING_COLUMNS})


def build_raw(ctx, item, result, args, raw_local, raw_s3_key, request_id, http_status):
    ok = result["status"] == "ok"
    job = result.get("job")
    meta = {
        "feature": FEATURE,
        "file": item["file"],
        "doc_type": item["doc_type"],
        "label": args.label,
        "route": item["route"],
        "pages": item["pages"],
        "region": ctx["region"],
        "account_id": ctx["account_id"],
        "bucket": ctx["bucket"],
        "input_s3_key": item["s3_input_key"],
        "raw_local": str(raw_local.relative_to(ROOT)).replace("\\", "/") if raw_local.is_relative_to(ROOT) else str(raw_local),
        "raw_s3_key": raw_s3_key,
        "started_at": result["started_at"],
        "finished_at": result["finished_at"],
        "t_start": result["t_start"],
        "t_end": result["t_end"],
        "latency_seconds": (result["t_end"] - result["t_start"]) if ok else None,
        "feature_types": [FEATURE],
        "status": result["status"],
        "request_id": request_id,
        "http_status": http_status,
        "api_calls": result["api_calls"],
        "async": (
            {
                "job_id": job["job_id"],
                "job_status": job["job_status"],
                "poll_count": job["poll_count"],
                "poll_seconds": job["poll_seconds"],
                "next_token_pages": job["next_token_pages"],
            }
            if job
            else None
        ),
        "pagination": (
            "sync: toan bo response AnalyzeDocument, khong co NextToken"
            if item["route"] == "sync"
            else "async: lay het cac trang NextToken cua GetDocumentAnalysis"
        ),
    }
    if not ok:
        meta["error"] = {
            "step": result.get("error_step", ""),
            "code": result.get("error_code", ""),
            "http_status": result.get("error_http_status"),
            "message": result.get("error_message", ""),
        }
    return {"metadata": meta, "response": result["response"]}


def plan_table(plan, gt_rows):
    slots_by_file = {}
    for row in gt_rows:
        if row.get("scorable") == "yes":
            slots_by_file[row["file"]] = slots_by_file.get(row["file"], 0) + 1
    lines = ["| File | Loại | Định dạng | Trang | Đường gọi | Slot chấm được |", "|---|---|---|---|---|---|"]
    for p in plan:
        lines.append(
            f"| {p['file']} | {p['doc_type']} | {p['format']} | {p['pages']} | {p['route']} | {slots_by_file.get(p['file'], 0)} |"
        )
    sync = [p for p in plan if p["route"] == "sync"]
    async_ = [p for p in plan if p["route"] == "async"]
    lines.append("")
    lines.append(
        f"Tong: {len(plan)} file, {sum(slots_by_file.get(p['file'], 0) for p in plan)} slot cham duoc; "
        f"{len(sync)} sync 1 trang ({sum(slots_by_file.get(p['file'], 0) for p in sync)} slot), "
        f"{len(async_)} async nhieu trang ({sum(slots_by_file.get(p['file'], 0) for p in async_)} slot)."
    )
    lines.append("FeatureTypes = [\"FORMS\"], khong gui QueriesConfig.")
    return lines


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Do FORMS tren AWS Textract (khong retry).")
    parser.add_argument("--region", default=None)
    parser.add_argument("--bucket", default=None)
    parser.add_argument("--label", choices=["bench", "probe"], default="bench")
    parser.add_argument("--files", default=None, help="Danh sach file (chi dung voi --label probe)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--async-timeout", type=float, default=DEFAULT_ASYNC_TIMEOUT)
    parser.add_argument("--poll-interval", type=float, default=DEFAULT_POLL_INTERVAL)
    args = parser.parse_args(argv)

    try:
        plan, gt_rows, _config = build_plan_checked()
    except (PlanError, OSError, ValueError) as exc:
        eprint(f"Loi plan: {exc}")
        return 1
    plan_by_file = {p["file"]: p for p in plan}

    if args.dry_run:
        print("\n".join(plan_table(plan, gt_rows)))
        return 0

    raw_dir, timing_csv, raw_s3_prefix, input_prefix = label_paths(args.label)
    selected = plan
    if args.files:
        if args.label != "probe":
            eprint("--files chi dung voi --label probe; bench luon do du 30 file.")
            return 1
        wanted = [f.strip() for f in args.files.split(",") if f.strip()]
        unknown = [f for f in wanted if f not in plan_by_file]
        if unknown:
            eprint(f"File khong co trong plan: {', '.join(unknown)}")
            return 1
        selected = [dict(plan_by_file[f]) for f in wanted]
    elif args.label == "bench" and len(plan) != EXPECTED_FILES:
        eprint(f"Plan chi co {len(plan)} file, can {EXPECTED_FILES}.")
        return 1
    else:
        selected = [dict(p) for p in plan]

    existing = read_timing(timing_csv)
    done = {r["file"]: r for r in existing if r.get("label", args.label) == args.label}
    for item in selected:
        name = item["file"]
        raw_path = raw_dir / f"{name}.json"
        if name in done:
            continue
        if raw_path.is_file():
            eprint(f"Raw {raw_path} da ton tai nhung chua co dong timing; dung lai de tranh ghi de/khong ro trang thai.")
            return 1
    todo = [p for p in selected if p["file"] not in done]
    if not todo:
        print(f"Khong con file nao can goi ({len(selected)} file da co trong {timing_csv.name}).")
        return 0

    try:
        ctx = preflight(region=args.region, bucket=args.bucket)
    except PreflightError as exc:
        eprint(str(exc))
        return 2
    print(f"Feature: {FEATURE} | Region: {ctx['region']} | Account: {ctx['account_id']} | Bucket: {ctx['bucket']} | Label: {args.label}")
    print(f"Can goi {len(todo)} file; bo qua {len(selected) - len(todo)} file da co trong timing CSV.")
    for item in todo:
        item["s3_input_key"] = f"{input_prefix}/{item['file']}"

    stop_code = 0
    for idx, item in enumerate(todo, 1):
        name = item["file"]
        raw_local = raw_dir / f"{name}.json"
        raw_s3_key = f"{raw_s3_prefix}/{name}.json"

        # Upload file mau len S3 truoc khi bat dong ho.
        try:
            upload_file(ctx["s3"], ctx["bucket"], item["s3_input_key"], ROOT / "samples" / name)
        except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
            code, http_status, message = error_fields(exc)
            row = {
                "file": name, "doc_type": item["doc_type"], "route": item["route"], "pages": item["pages"],
                "feature": FEATURE, "region": ctx["region"], "label": args.label,
                "started_at": utc_now_iso(), "finished_at": utc_now_iso(), "status": "error",
                "api_calls": 0, "error_step": "upload", "error_code": code,
                "error_http_status": http_status, "error_message": message,
                "raw_local": "", "raw_s3_key": "",
            }
            append_timing(timing_csv, row)
            print(f"[{idx}/{len(todo)}] {name}: LOI upload {code} {message}")
            if is_throttle(code, http_status) or is_auth_error(code):
                stop_code = 3 if is_throttle(code, http_status) else 2
                eprint("Dung ngay, khong retry.")
                break
            continue

        result = run_one(ctx, item, None, args, feature=FEATURE)
        ok = result["status"] == "ok"
        request_id = http_status = None
        if ok and isinstance(result.get("response"), dict):
            meta = result["response"].get("ResponseMetadata") or {}
            request_id = meta.get("RequestId")
            http_status = meta.get("HTTPStatusCode")
        raw_doc = build_raw(ctx, item, result, args, raw_local, raw_s3_key, request_id, http_status)
        write_json(raw_local, raw_doc)

        raw_upload_note = ""
        if ok:
            try:
                with open(raw_local, "rb") as fh:
                    ctx["s3"].put_object(
                        Bucket=ctx["bucket"], Key=raw_s3_key, Body=fh.read(),
                        ContentType="application/json",
                    )
            except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
                code, _, message = error_fields(exc)
                raw_upload_note = f" (raw S3 upload loi {code}: {message})"
                eprint(f"Canh bao: raw {name} chua len duoc S3: {code} {message}")
                raw_s3_key = ""

        job = result.get("job") or {}
        job_id = job.get("job_id", "")
        latency = (result["t_end"] - result["t_start"]) if ok else None
        row = {
            "file": name, "doc_type": item["doc_type"], "route": item["route"], "pages": item["pages"],
            "feature": FEATURE, "region": ctx["region"], "label": args.label,
            "started_at": result["started_at"], "finished_at": result["finished_at"],
            "t_start": f"{result['t_start']:.6f}", "t_end": f"{result['t_end']:.6f}",
            "latency_seconds": f"{latency:.4f}" if latency is not None else "",
            "status": result["status"], "api_calls": result["api_calls"],
            "error_step": result.get("error_step", ""), "error_code": result.get("error_code", ""),
            "error_http_status": result.get("error_http_status", ""),
            "error_message": result.get("error_message", ""),
            "job_id": job_id, "job_status": job.get("job_status", ""),
            "poll_count": job.get("poll_count", ""),
            "poll_seconds": f"{job['poll_seconds']:.4f}" if job else "",
            "next_token_pages": job.get("next_token_pages", ""),
            "raw_local": str(raw_local.relative_to(ROOT)).replace("\\", "/"),
            "raw_s3_key": raw_s3_key,
        }
        append_timing(timing_csv, row)
        if ok:
            extra = f", job {job_id} poll {job['poll_count']}x" if job else ""
            print(f"[{idx}/{len(todo)}] {name}: ok {latency:.2f}s ({item['route']}{extra}){raw_upload_note}")
        else:
            print(f"[{idx}/{len(todo)}] {name}: {result['status'].upper()} buoc {result.get('error_step', '')} "
                  f"{result.get('error_code', '')} {result.get('error_message', '')}")
            code = result.get("error_code", "")
            if result["status"] == "throttled":
                stop_code = 3
                eprint("Bi throttle: dung ngay, khong retry.")
                break
            if is_auth_error(code):
                stop_code = 2
                eprint("Loi xac thuc: dung ngay, khong retry.")
                break

    final_rows = read_timing(timing_csv)
    final_done = {r["file"]: r for r in final_rows if r.get("label", args.label) == args.label}
    all_ok = all(final_done.get(p["file"], {}).get("status") == "ok" for p in selected)
    if stop_code:
        return stop_code
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
