"""Do Queries tren AWS: 30 file, moi file goi dung mot lan, khong retry.

Sync (AnalyzeDocument) cho file 1 trang (20 file, 168 slot chấm được);
async (StartDocumentAnalysis, Pages ["*"] trên mọi query) cho PDF nhiều trang
(10 file, 152 query gửi, 151 slot chấm được). Raw lưu local + S3; metadata
kèm trong file raw. Preflight STS/S3 chạy trước mọi lời gọi Textract.

    python benchmark/run_queries.py --dry-run
    python benchmark/run_queries.py --region us-east-1
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aws_common  # noqa: E402
from aws_common import (  # noqa: E402
    NO_RETRY,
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
    payload_queries,
)

TIMING_COLUMNS = [
    "file", "doc_type", "route", "pages", "query_count", "region", "label",
    "started_at", "finished_at", "t_start", "t_end", "latency_seconds", "status",
    "api_calls", "error_step", "error_code", "error_http_status", "error_message",
    "job_id", "job_status", "poll_count", "poll_seconds", "next_token_pages",
    "raw_local", "raw_s3_key",
]
BENCH_RAW_DIR = ROOT / "evidence" / "w4" / "sv1" / "raw" / "queries"
BENCH_TIMING_CSV = ROOT / "benchmark" / "results" / "queries-timing.csv"
BENCH_RAW_S3_PREFIX = "benchmark/raw/queries"
PROBE_RAW_DIR = ROOT / "evidence" / "w4" / "sv1" / "probe" / "queries"
PROBE_TIMING_CSV = ROOT / "benchmark" / "results" / "probes" / "queries-timing.csv"
PROBE_RAW_S3_PREFIX = "benchmark/probes/raw/queries"
PROBE_INPUT_PREFIX = "benchmark/probes/inputs/queries"
DEFAULT_ASYNC_TIMEOUT = 180.0
DEFAULT_POLL_INTERVAL = 1.0
CONTENT_TYPES = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


class RunError(Exception):
    pass


def label_paths(label):
    if label == "probe":
        return PROBE_RAW_DIR, PROBE_TIMING_CSV, PROBE_RAW_S3_PREFIX, PROBE_INPUT_PREFIX
    return BENCH_RAW_DIR, BENCH_TIMING_CSV, BENCH_RAW_S3_PREFIX, None


def read_timing(path):
    if not path.is_file():
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def append_timing(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.is_file() and path.stat().st_size > 0
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=TIMING_COLUMNS)
        if not exists:
            writer.writeheader()
        writer.writerow({c: ("" if row.get(c) is None else row.get(c)) for c in TIMING_COLUMNS})


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))


def upload_file(s3, bucket, key, path):
    suffix = Path(path).suffix.lower()
    s3.upload_file(
        str(path),
        bucket,
        key,
        ExtraArgs={"ContentType": CONTENT_TYPES.get(suffix, "application/octet-stream")},
    )


def _feature_kwargs(feature, queries):
    kwargs = {"FeatureTypes": [feature]}
    if queries is not None:
        kwargs["QueriesConfig"] = {"Queries": queries}
    return kwargs


def run_sync(textract, bucket, item, queries, feature="QUERIES"):
    started_at = utc_now_iso()
    t_start = time.perf_counter()
    api_calls = 1
    resp = textract.analyze_document(
        Document={"S3Object": {"Bucket": bucket, "Name": item["s3_input_key"]}},
        **_feature_kwargs(feature, queries),
    )
    t_end = time.perf_counter()
    finished_at = utc_now_iso()
    return {
        "status": "ok",
        "response": resp,
        "api_calls": api_calls,
        "started_at": started_at,
        "finished_at": finished_at,
        "t_start": t_start,
        "t_end": t_end,
        "job": None,
    }


def run_async(textract, bucket, item, queries, timeout, poll_interval, feature="QUERIES"):
    started_at = utc_now_iso()
    t_start = time.perf_counter()
    api_calls = 0
    job = {"job_id": "", "job_status": "", "poll_count": 0, "poll_seconds": 0.0, "next_token_pages": 0}
    step = "start"
    try:
        api_calls += 1
        start = textract.start_document_analysis(
            DocumentLocation={"S3Object": {"Bucket": bucket, "Name": item["s3_input_key"]}},
            **_feature_kwargs(feature, queries),
        )
        job["job_id"] = start["JobId"]
        step = "poll"
        page = None
        first = True
        while True:
            if not first:
                time.sleep(poll_interval)
            first = False
            p0 = time.perf_counter()
            api_calls += 1
            page = textract.get_document_analysis(JobId=job["job_id"])
            job["poll_seconds"] += time.perf_counter() - p0
            job["poll_count"] += 1
            status = page.get("JobStatus")
            if status != "IN_PROGRESS":
                break
            if time.perf_counter() - t_start > timeout:
                raise RunTimeout(f"Async qua {timeout:.0f} s van IN_PROGRESS")
        job["job_status"] = status or ""
        if status == "FAILED":
            t_end = time.perf_counter()
            return {
                "status": "error",
                "error_step": "poll",
                "error_code": "JobFailed",
                "error_http_status": None,
                "error_message": str(page.get("StatusMessage") or "Textract job FAILED"),
                "response": {"JobStatus": "FAILED", "StatusMessage": page.get("StatusMessage")},
                "api_calls": api_calls,
                "started_at": started_at,
                "finished_at": utc_now_iso(),
                "t_start": t_start,
                "t_end": t_end,
                "job": job,
            }
        blocks = list(page.get("Blocks") or [])
        step = "pagination"
        next_token = page.get("NextToken")
        while next_token:
            p0 = time.perf_counter()
            api_calls += 1
            page = textract.get_document_analysis(JobId=job["job_id"], NextToken=next_token)
            job["poll_seconds"] += time.perf_counter() - p0
            job["next_token_pages"] += 1
            blocks.extend(page.get("Blocks") or [])
            next_token = page.get("NextToken")
        t_end = time.perf_counter()
        response = {
            "JobStatus": status,
            "DocumentMetadata": page.get("DocumentMetadata") or {},
            "Blocks": blocks,
        }
        for key in ("Warnings", "ModelVersion", "AnalyzeDocumentModelVersion"):
            if page.get(key) is not None:
                response[key] = page[key]
        return {
            "status": "ok",
            "response": response,
            "api_calls": api_calls,
            "started_at": started_at,
            "finished_at": utc_now_iso(),
            "t_start": t_start,
            "t_end": t_end,
            "job": job,
        }
    except RunTimeout as exc:
        t_end = time.perf_counter()
        return {
            "status": "error",
            "error_step": step,
            "error_code": "Timeout",
            "error_http_status": None,
            "error_message": str(exc),
            "response": {"JobStatus": job["job_status"] or "IN_PROGRESS", "Blocks": []},
            "api_calls": api_calls,
            "started_at": started_at,
            "finished_at": utc_now_iso(),
            "t_start": t_start,
            "t_end": t_end,
            "job": job,
        }


class RunTimeout(Exception):
    pass


def error_result(exc, step, api_calls, started_at, t_start, job=None):
    code, http_status, message = error_fields(exc)
    status = "throttled" if is_throttle(code, http_status) else "error"
    return {
        "status": status,
        "error_step": step,
        "error_code": code,
        "error_http_status": http_status,
        "error_message": message,
        "response": None,
        "api_calls": api_calls,
        "started_at": started_at,
        "finished_at": utc_now_iso(),
        "t_start": t_start,
        "t_end": time.perf_counter(),
        "job": job,
    }


def run_one(ctx, item, queries, args, feature="QUERIES"):
    textract = ctx["textract"]
    bucket = ctx["bucket"]
    started_at = utc_now_iso()
    t_start = time.perf_counter()
    try:
        if item["route"] == "sync":
            result = run_sync(textract, bucket, item, queries, feature=feature)
        else:
            result = run_async(
                textract, bucket, item, queries, args.async_timeout, args.poll_interval, feature=feature
            )
    except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
        result = error_result(exc, "analyze" if item["route"] == "sync" else "start", 1, started_at, t_start)
    return result


def build_raw(ctx, item, queries, result, args, raw_local, raw_s3_key, request_id, http_status):
    ok = result["status"] == "ok"
    job = result.get("job")
    meta = {
        "feature": "QUERIES",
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
        "query_count": item["query_count"],
        "queries_sent": queries,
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


def plan_table(plan):
    lines = ["| File | Loại | Định dạng | Trang | Đường gọi | Số query |", "|---|---|---|---|---|---|"]
    for p in plan:
        lines.append(f"| {p['file']} | {p['doc_type']} | {p['format']} | {p['pages']} | {p['route']} | {p['query_count']} |")
    sync = [p for p in plan if p["route"] == "sync"]
    async_ = [p for p in plan if p["route"] == "async"]
    lines.append("")
    lines.append(
        f"Tong: {len(plan)} file, {len(sync)} sync ({sum(p['query_count'] for p in sync)} query), "
        f"{len(async_)} async ({sum(p['query_count'] for p in async_)} query)."
    )
    return lines


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Do Queries tren AWS Textract (khong retry).")
    parser.add_argument("--region", default=None)
    parser.add_argument("--bucket", default=None)
    parser.add_argument("--label", choices=["bench", "probe"], default="bench")
    parser.add_argument("--files", default=None, help="Danh sach file (chi dung voi --label probe)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--async-timeout", type=float, default=DEFAULT_ASYNC_TIMEOUT)
    parser.add_argument("--poll-interval", type=float, default=DEFAULT_POLL_INTERVAL)
    args = parser.parse_args(argv)

    try:
        plan, _gt_rows, _config = build_plan_checked()
    except (PlanError, OSError, ValueError) as exc:
        eprint(f"Loi plan: {exc}")
        return 1
    plan_by_file = {p["file"]: p for p in plan}

    if args.dry_run:
        print("\n".join(plan_table(plan)))
        return 0

    raw_dir, timing_csv, raw_s3_prefix, probe_input_prefix = label_paths(args.label)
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
        selected = [plan_by_file[f] for f in wanted]
    elif args.label == "bench" and len(plan) != EXPECTED_FILES:
        eprint(f"Plan chi co {len(plan)} file, can {EXPECTED_FILES}.")
        return 1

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
    print(f"Region: {ctx['region']} | Account: {ctx['account_id']} | Bucket: {ctx['bucket']} | Label: {args.label}")
    print(f"Can goi {len(todo)} file; bo qua {len(selected) - len(todo)} file da co trong timing CSV.")
    if probe_input_prefix:
        for item in todo:
            item["s3_input_key"] = f"{probe_input_prefix}/{item['file']}"

    stop_code = 0
    for idx, item in enumerate(todo, 1):
        name = item["file"]
        raw_local = raw_dir / f"{name}.json"
        raw_s3_key = f"{raw_s3_prefix}/{name}.json"
        query_count = item["query_count"]
        queries = payload_queries(item)

        # Upload file mau len S3 truoc khi bat dong ho.
        try:
            upload_file(ctx["s3"], ctx["bucket"], item["s3_input_key"], ROOT / "samples" / name)
        except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
            code, http_status, message = error_fields(exc)
            row = {
                "file": name, "doc_type": item["doc_type"], "route": item["route"], "pages": item["pages"],
                "query_count": query_count, "region": ctx["region"], "label": args.label,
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

        result = run_one(ctx, item, queries, args)
        ok = result["status"] == "ok"
        request_id = http_status = None
        if ok and isinstance(result.get("response"), dict):
            meta = result["response"].get("ResponseMetadata") or {}
            request_id = meta.get("RequestId")
            http_status = meta.get("HTTPStatusCode")
        raw_doc = build_raw(ctx, item, queries, result, args, raw_local, raw_s3_key, request_id, http_status)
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
            "query_count": query_count, "region": ctx["region"], "label": args.label,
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
            print(f"[{idx}/{len(todo)}] {name}: ok {latency:.2f}s ({item['route']}, {query_count} query{extra}){raw_upload_note}")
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
