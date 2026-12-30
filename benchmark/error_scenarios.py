"""Cac kich ban loi theo protocol muc 11: moi kich ban goi dung mot lan, khong retry.

File dau vao tao o evidence/w4/sv1/error-inputs/ (ngoai samples/), khong nam
trong 30 file benchmark. Ket qua ghi benchmark/results/queries-error-scenarios.csv.
Kich ban da co trong CSV se duoc bo qua (khong goi lai).
"""
import argparse
import csv
import sys
import time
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

ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = ROOT / "evidence" / "w4" / "sv1" / "error-inputs"
OUT_CSV = ROOT / "benchmark" / "results" / "queries-error-scenarios.csv"
S3_PREFIX = "benchmark/error-inputs"
ASYNC_POLL_TIMEOUT = 45.0
POLL_INTERVAL = 1.0
COLUMNS = [
    "scenario", "input_file", "input_bytes", "api", "route", "query_count", "region",
    "timestamp", "error_code", "error_http_status", "error_message", "calls", "outcome", "note",
]
SCENARIOS = [
    "bad_format_txt", "bad_format_fake_pdf", "empty_file",
    "sync_multipage", "query_limit_sync", "query_limit_async",
]


def make_pdf(path, pages):
    import pymupdf

    doc = pymupdf.open()
    for i in range(pages):
        page = doc.new_page()
        page.insert_text((72, 72), f"Benchmark error scenario test page {i + 1}.")
        page.insert_text((72, 100), "This synthetic document is not a sample.")
    doc.save(str(path))
    doc.close()


def synthetic_queries(count, with_pages_star):
    out = []
    for i in range(count):
        q = {"Text": f"What is field number {i + 1}?", "Alias": f"field_{i + 1:02d}"}
        if with_pages_star:
            q["Pages"] = ["*"]
        out.append(q)
    return out


def ensure_inputs():
    """Tao cac file dau vao neu chua co (khong xoa file da co)."""
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    txt = INPUT_DIR / "not-a-document.txt"
    fake = INPUT_DIR / "fake-document.pdf"
    empty = INPUT_DIR / "empty-file.pdf"
    one = INPUT_DIR / "synthetic-1page.pdf"
    two = INPUT_DIR / "synthetic-2page.pdf"
    if not txt.exists():
        txt.write_text("This is plain text, not a scanned document.\n", encoding="utf-8")
    if not fake.exists():
        fake.write_text("This file is named .pdf but contains plain text, not a PDF.\n", encoding="utf-8")
    if not empty.exists():
        empty.write_bytes(b"")
    if not one.exists():
        make_pdf(one, 1)
    if not two.exists():
        make_pdf(two, 2)
    return {
        # FeatureTypes QUERIES bat buoc phai co QueriesConfig, thieu thi Textract
        # tra loi ve hinh dang request chu khong phai ve file. Vi vay moi kich ban
        # gui kem 1 query hop le de loi thu duoc la loi that cua file/dinh dang.
        "bad_format_txt": (txt, "sync", 1),
        "bad_format_fake_pdf": (fake, "sync", 1),
        "empty_file": (empty, "sync", 1),
        "sync_multipage": (two, "sync", 1),
        "query_limit_sync": (one, "sync", 16),
        "query_limit_async": (two, "async", 31),
    }


def read_done(path):
    if not path.is_file():
        return {}
    with open(path, newline="", encoding="utf-8") as fh:
        return {r["scenario"]: r for r in csv.DictReader(fh)}


def append_row(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.is_file() and path.stat().st_size > 0
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        if not exists:
            writer.writeheader()
        writer.writerow({c: ("" if row.get(c) is None else row.get(c)) for c in COLUMNS})


def upload(s3, bucket, key, path):
    content_type = "application/pdf" if path.suffix.lower() == ".pdf" else "text/plain"
    s3.upload_file(str(path), bucket, key, ExtraArgs={"ContentType": content_type})


def call_sync(textract, bucket, key, queries):
    kwargs = {
        "Document": {"S3Object": {"Bucket": bucket, "Name": key}},
        "FeatureTypes": ["QUERIES"],
    }
    if queries:
        kwargs["QueriesConfig"] = {"Queries": queries}
    return textract.analyze_document(**kwargs)


def call_async(textract, bucket, key, queries):
    start = textract.start_document_analysis(
        DocumentLocation={"S3Object": {"Bucket": bucket, "Name": key}},
        FeatureTypes=["QUERIES"],
        QueriesConfig={"Queries": queries},
    )
    job_id = start["JobId"]
    calls = 1
    deadline = time.perf_counter() + ASYNC_POLL_TIMEOUT
    status = ""
    message = ""
    while time.perf_counter() < deadline:
        page = textract.get_document_analysis(JobId=job_id)
        calls += 1
        status = page.get("JobStatus") or ""
        if status == "FAILED":
            return {"error_code": "JobFailed", "error_http_status": None,
                    "error_message": str(page.get("StatusMessage") or "Textract job FAILED"),
                    "calls": calls, "outcome": "error", "note": f"job {job_id} FAILED"}
        if status in ("SUCCEEDED", "PARTIAL_SUCCESS"):
            return {"error_code": "", "error_http_status": None, "error_message": "",
                    "calls": calls, "outcome": "no_error", "note": f"job {job_id} {status} (ngoai du kien)"}
        time.sleep(POLL_INTERVAL)
    return {"error_code": "Timeout", "error_http_status": None,
            "error_message": f"Job van IN_PROGRESS sau {ASYNC_POLL_TIMEOUT:.0f} s",
            "calls": calls, "outcome": "error", "note": f"job {job_id} chua ket thuc"}


def run_scenario(ctx, scenario, path, route, query_count):
    name = path.name
    key = f"{S3_PREFIX}/{name}"
    row = {
        "scenario": scenario, "input_file": name, "input_bytes": path.stat().st_size,
        "api": "AnalyzeDocument" if route == "sync" else "StartDocumentAnalysis",
        "route": route, "query_count": query_count, "region": ctx["region"],
        "timestamp": utc_now_iso(), "calls": 0,
    }
    try:
        upload(ctx["s3"], ctx["bucket"], key, path)
    except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
        code, http_status, message = error_fields(exc)
        row.update({"error_code": code, "error_http_status": http_status, "error_message": message,
                    "calls": 0, "outcome": "error", "note": "loi upload S3, chua goi Textract"})
        return row
    queries = synthetic_queries(query_count, with_pages_star=(route == "async")) if query_count else []
    try:
        if route == "sync":
            call_sync(ctx["textract"], ctx["bucket"], key, queries)
            row.update({"outcome": "no_error", "note": "Textract chap nhan (ngoai du kien)"})
        else:
            res = call_async(ctx["textract"], ctx["bucket"], key, queries)
            row.update(res)
    except (aws_common.ClientError, aws_common.BotoCoreError) as exc:
        code, http_status, message = error_fields(exc)
        row.update({
            "error_code": code, "error_http_status": http_status,
            "error_message": message[:500], "calls": 1,
            "outcome": "throttled" if is_throttle(code, http_status) else "error",
        })
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description="Chay cac kich ban loi Textract (mot lan moi kich ban).")
    parser.add_argument("--region", default=None)
    parser.add_argument("--bucket", default=None)
    args = parser.parse_args(argv)

    inputs = ensure_inputs()
    done = read_done(OUT_CSV)
    todo = [s for s in SCENARIOS if s not in done]
    if not todo:
        print(f"Tat ca {len(SCENARIOS)} kich ban da co trong {OUT_CSV.name}; khong goi lai.")
        return 0
    try:
        ctx = preflight(region=args.region, bucket=args.bucket)
    except PreflightError as exc:
        eprint(str(exc))
        return 2
    print(f"Region: {ctx['region']} | Account: {ctx['account_id']} | Bucket: {ctx['bucket']}")
    stop = 0
    for scenario in todo:
        path, route, query_count = inputs[scenario]
        row = run_scenario(ctx, scenario, path, route, query_count)
        append_row(OUT_CSV, row)
        print(f"{scenario}: {row['outcome']} {row.get('error_code', '')} "
              f"HTTP {row.get('error_http_status', '')} calls={row.get('calls', '')} "
              f"{str(row.get('error_message', ''))[:120]}")
        if row["outcome"] == "throttled":
            eprint("Bi throttle: dung ngay, khong retry.")
            stop = 3
            break
        if is_auth_error(row.get("error_code", "")):
            eprint("Loi xac thuc: dung ngay, khong retry.")
            stop = 2
            break
    return stop


if __name__ == "__main__":
    sys.exit(main())
