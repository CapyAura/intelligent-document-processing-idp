"""Tai thu nho theo protocol muc 11: mot vong 5 request sync dong thoi.

Chi chay sau khi 30 file benchmark da do xong (queries-timing.csv du 30 dong
label bench, status ok). Gap ThrottlingException/HTTP 429 la dung ngay, khong
retry, ghi lai request nao loi. Ket qua chi mo ta, khong ngoai suy.

    python benchmark/load_test.py --region us-east-1
"""
import argparse
import csv
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aws_common  # noqa: E402
from aws_common import (  # noqa: E402
    PreflightError,
    eprint,
    error_fields,
    is_throttle,
    preflight,
    utc_now_iso,
)
from bench_plan import ROOT  # noqa: E402
from run_queries import read_timing, upload_file  # noqa: E402

TIMING_CSV = ROOT / "benchmark" / "results" / "queries-timing.csv"
OUT_CSV = ROOT / "benchmark" / "results" / "queries-load-test.csv"
SUMMARY_JSON = ROOT / "benchmark" / "results" / "queries-load-test-summary.json"
CONCURRENCY = 5
INPUT_PREFIX = "benchmark/load-test/inputs"
DEFAULT_FILES = [
    "leave-application-02.pdf",
    "payment-request-01.pdf",
    "service-contract-01.pdf",
    "staff-id-replacement-02.pdf",
    "student-confirmation-01.pdf",
]
COLUMNS = [
    "run_at", "concurrency", "request_index", "file", "doc_type", "route", "query_count",
    "region", "started_at", "finished_at", "latency_seconds", "status", "error_code",
    "error_http_status", "error_message", "wall_seconds_round", "http_status",
]


def check_bench_done():
    rows = read_timing(TIMING_CSV)
    bench = {r["file"]: r for r in rows if r.get("label", "bench") == "bench"}
    not_ok = {f: r.get("status") for f, r in bench.items() if r.get("status") != "ok"}
    if len(bench) < 30 or not_ok:
        return f"30 file benchmark chua do xong: co {len(bench)} dong, trang thai khong ok: {not_ok}"
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Tai thu nho: 5 request sync dong thoi, mot vong.")
    parser.add_argument("--region", default=None)
    parser.add_argument("--bucket", default=None)
    parser.add_argument("--files", default=",".join(DEFAULT_FILES))
    args = parser.parse_args(argv)

    problem = check_bench_done()
    if problem:
        eprint(problem + "\nChay benchmark/run_queries.py truoc khi tai thu nho.")
        return 1
    if OUT_CSV.exists() or SUMMARY_JSON.exists():
        eprint("Da co ket qua tai thu (mot vong duy nhat); khong tu dong ghi de.")
        return 1
    files = [f.strip() for f in args.files.split(",") if f.strip()]
    if len(files) != CONCURRENCY:
        eprint(f"Can dung {CONCURRENCY} file cho mot vong, nhan duoc {len(files)}.")
        return 1

    from bench_plan import build_plan_checked

    plan, _gt, _cfg = build_plan_checked()
    plan_by_file = {p["file"]: p for p in plan}
    missing = [f for f in files if f not in plan_by_file]
    if missing:
        eprint(f"File khong co trong plan: {', '.join(missing)}")
        return 1
    bad = [f for f in files if plan_by_file[f]["route"] != "sync"]
    if bad:
        eprint(f"Tai thu chi dung 5 file 1 trang goi sync; file khong hop le: {', '.join(bad)}")
        return 1
    try:
        ctx = preflight(region=args.region, bucket=args.bucket)
    except PreflightError as exc:
        eprint(str(exc))
        return 2

    # Upload truoc khi do.
    for name in files:
        upload_file(ctx["s3"], ctx["bucket"], f"{INPUT_PREFIX}/{name}", ROOT / "samples" / name)

    barrier = threading.Barrier(CONCURRENCY + 1)
    results = [None] * CONCURRENCY
    wall = {"t0": 0.0, "t1": 0.0}

    def worker(index, name):
        item = plan_by_file[name]
        queries = [{"Text": q["text"], "Alias": q["alias"]} for q in item["queries"]]
        barrier.wait()
        started_at = utc_now_iso()
        t0 = time.perf_counter()
        row = {
            "request_index": index, "file": name, "doc_type": item["doc_type"], "route": "sync",
            "query_count": item["query_count"], "region": ctx["region"], "started_at": started_at,
            "status": "ok", "error_code": "", "error_http_status": "", "error_message": "", "http_status": "",
        }
        try:
            resp = ctx["textract"].analyze_document(
                Document={"S3Object": {"Bucket": ctx["bucket"], "Name": f"{INPUT_PREFIX}/{name}"}},
                FeatureTypes=["QUERIES"],
                QueriesConfig={"Queries": queries},
            )
            row["http_status"] = (resp.get("ResponseMetadata") or {}).get("HTTPStatusCode", "")
        except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
            code, http_status, message = error_fields(exc)
            row["error_code"] = code
            row["error_http_status"] = http_status if http_status is not None else ""
            row["error_message"] = message[:500]
            row["status"] = "throttled" if is_throttle(code, http_status) else "error"
        t1 = time.perf_counter()
        row["finished_at"] = utc_now_iso()
        row["latency_seconds"] = f"{t1 - t0:.4f}"
        results[index - 1] = row

    run_at = utc_now_iso()
    with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        futures = [pool.submit(worker, i + 1, name) for i, name in enumerate(files)]
        barrier.wait()
        wall["t0"] = time.perf_counter()
        for fut in futures:
            fut.result()
        wall["t1"] = time.perf_counter()
    wall_seconds = wall["t1"] - wall["t0"]

    for row in results:
        row["run_at"] = run_at
        row["concurrency"] = CONCURRENCY
        row["wall_seconds_round"] = f"{wall_seconds:.4f}"
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        for row in results:
            writer.writerow({c: row.get(c, "") for c in COLUMNS})
    ok_count = sum(1 for r in results if r["status"] == "ok")
    throttled = [r for r in results if r["status"] == "throttled"]
    errors = [r for r in results if r["status"] != "ok"]
    summary = {
        "round": 1,
        "concurrency": CONCURRENCY,
        "files": files,
        "region": ctx["region"],
        "account_id": ctx["account_id"],
        "started_at": run_at,
        "finished_at": utc_now_iso(),
        "wall_seconds": round(wall_seconds, 4),
        "request_count": len(results),
        "ok_count": ok_count,
        "error_count": len(errors),
        "throttled_count": len(throttled),
        "stop_reason": (
            "ThrottlingException/HTTP 429 o request " + ", ".join(r["file"] for r in throttled)
            if throttled else ("mot so request loi khac" if errors else "hoan tat mot vong")
        ),
    }
    SUMMARY_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wall {wall_seconds:.2f}s | ok {ok_count}/{len(results)} | loi {len(errors)} | throttle {len(throttled)}")
    for row in results:
        print(f"  #{row['request_index']} {row['file']}: {row['status']} {row['latency_seconds']}s "
              f"{row['error_code']} {row['error_message'][:100]}")
    return 0 if not throttled else 3


if __name__ == "__main__":
    sys.exit(main())
