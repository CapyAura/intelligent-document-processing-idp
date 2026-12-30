"""Plan do Queries: 30 file, duong goi sync/async, query gui di.

Dung chung cho run_queries.py, load_test.py va score.py. Khong goi AWS, khong
doc file samples ngoai viec dem so trang PDF.
"""
import csv
import json
import os
from pathlib import Path


def file_pages(path):
    """So trang cua file mau: PDF dem bang pypdf, anh la 1 trang."""
    suffix = os.path.splitext(str(path))[1].lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        return len(PdfReader(str(path)).pages)
    if suffix in (".jpg", ".jpeg", ".png"):
        return 1
    raise ValueError(f"dinh dang file khong ho tro: {path}")


ROOT = Path(__file__).resolve().parent.parent
GT_ALIGNED = ROOT / "benchmark" / "gt-aligned.csv"
CONFIG_PATH = ROOT / "config" / "query-config.json"
SAMPLES_DIR = ROOT / "samples"

DOC_TYPE_ORDER = [
    "lease-agreement",
    "employment-contract",
    "service-contract",
    "sale-contract",
    "staff-id-replacement",
    "leave-application",
    "payment-request",
    "transfer-request",
    "student-confirmation",
]
EXPECTED_FILES = 30
EXPECTED_SYNC_FILES = 20
EXPECTED_ASYNC_FILES = 10
EXPECTED_SLOTS = 319
EXPECTED_SYNC_SLOTS = 168
EXPECTED_ASYNC_SLOTS = 151


class PlanError(Exception):
    pass


def load_config(path=CONFIG_PATH):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_gt_rows(path=GT_ALIGNED):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def file_format(name):
    return "PDF" if name.lower().endswith(".pdf") else "JPG"


def build_plan(gt_rows, config, samples_dir=SAMPLES_DIR):
    """Tra ve danh sach file theo ten, kem route va query gui di."""
    doc_type_by_file = {}
    for row in gt_rows:
        prev = doc_type_by_file.setdefault(row["file"], row["doc_type"])
        if prev != row["doc_type"]:
            raise PlanError(f"file {row['file']} co hai doc_type: {prev} / {row['doc_type']}")
    files = sorted(doc_type_by_file)
    plan = []
    for name in files:
        doc_type = doc_type_by_file[name]
        doc_cfg = config["document_types"].get(doc_type)
        if doc_cfg is None:
            raise PlanError(f"doc_type {doc_type} khong co trong config")
        path = Path(samples_dir) / name
        if not path.is_file():
            raise PlanError(f"thieu file mau: {path}")
        pages = file_pages(path)
        route = "sync" if pages == 1 else "async"
        queries = [
            {"alias": q["alias"], "field": q["field"], "text": q["text"]}
            for q in doc_cfg["queries"]
        ]
        plan.append(
            {
                "file": name,
                "doc_type": doc_type,
                "format": file_format(name),
                "pages": pages,
                "route": route,
                "queries": queries,
                "query_count": len(queries),
                "s3_input_key": f"benchmark/inputs/queries/{name}",
            }
        )
    return plan


def check_limits(plan, config):
    limits = config["limits"]
    sync_max = int(limits["max_queries_per_page_sync"])
    async_max = int(limits["max_queries_per_page_async"])
    errors = []
    for item in plan:
        cap = sync_max if item["route"] == "sync" else async_max
        if item["query_count"] > cap:
            errors.append(
                f"{item['file']}: {item['query_count']} query > gioi han {cap} ({item['route']})"
            )
    return errors


def check_plan_shape(plan, gt_rows=None):
    """Cac con so cua protocol muc 2 va 6.2. Lech la dung.

    Slot chấm được tính theo gt-aligned (scorable = yes). lease-agreement-01
    có 14 query cấu hình nhưng chỉ 13 slot chấm được (1 excluded), nên tổng
    scorable của 10 file async là 151 chứ không phải 152.
    """
    errors = check_limits(plan, load_config())
    if gt_rows is None:
        gt_rows = load_gt_rows()
    if len(plan) != EXPECTED_FILES:
        errors.append(f"so file {len(plan)} != {EXPECTED_FILES}")
    sync_files = [p for p in plan if p["route"] == "sync"]
    async_files = [p for p in plan if p["route"] == "async"]
    if len(sync_files) != EXPECTED_SYNC_FILES:
        errors.append(f"so file sync {len(sync_files)} != {EXPECTED_SYNC_FILES}")
    if len(async_files) != EXPECTED_ASYNC_FILES:
        errors.append(f"so file async {len(async_files)} != {EXPECTED_ASYNC_FILES}")
    route_by_file = {p["file"]: p["route"] for p in plan}
    scorable_sync = sum(1 for r in gt_rows if r["scorable"] == "yes" and route_by_file.get(r["file"]) == "sync")
    scorable_async = sum(1 for r in gt_rows if r["scorable"] == "yes" and route_by_file.get(r["file"]) == "async")
    if scorable_sync != EXPECTED_SYNC_SLOTS:
        errors.append(f"so slot sync cham duoc {scorable_sync} != {EXPECTED_SYNC_SLOTS}")
    if scorable_async != EXPECTED_ASYNC_SLOTS:
        errors.append(f"so slot async cham duoc {scorable_async} != {EXPECTED_ASYNC_SLOTS}")
    unknown = [p["file"] for p in plan if p["doc_type"] not in DOC_TYPE_ORDER]
    if unknown:
        errors.append(f"doc_type la: {unknown}")
    return errors


def payload_queries(item):
    """Danh sach query gui Textract dung protocol muc 6.2."""
    out = []
    for q in item["queries"]:
        entry = {"Text": q["text"], "Alias": q["alias"]}
        if item["route"] == "async":
            entry["Pages"] = ["*"]
        out.append(entry)
    return out


def build_plan_checked(config_path=CONFIG_PATH, gt_path=GT_ALIGNED, samples_dir=SAMPLES_DIR):
    config = load_config(config_path)
    gt_rows = load_gt_rows(gt_path)
    plan = build_plan(gt_rows, config, samples_dir)
    errors = check_plan_shape(plan, gt_rows)
    if errors:
        raise PlanError("; ".join(errors))
    return plan, gt_rows, config
