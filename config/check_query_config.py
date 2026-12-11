"""Soat config/query-config.json voi samples/ground-truth.csv.

Chay: python config/check_query_config.py
Thoat ma 1 neu co loi. Khong can thu vien ngoai.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "query-config.json"
CSV_PATH = ROOT / "samples" / "ground-truth.csv"


def load_ground_truth():
    """Tra ve {file: {field, ...}}, {file: max_page}, so dong du lieu."""
    fields, pages, rows = {}, {}, 0
    with CSV_PATH.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            name = row["file"]
            fields.setdefault(name, set()).add(row["field"])
            pages[name] = max(pages.get(name, 0), int(row["page"]))
            rows += 1
    return fields, pages, rows


def match_files(patterns, all_files):
    """Glob khong de quy trong samples/; tra ve set ten file khop."""
    matched = set()
    for pattern in patterns:
        matched.update(p.name for p in (ROOT / "samples").glob(pattern))
    return matched & all_files


def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    gt_fields, gt_pages, gt_rows = load_ground_truth()
    limits = config["limits"]
    errors = []
    seen = {}

    for doc_type, spec in config["document_types"].items():
        files = match_files(spec["files"], set(gt_fields))
        if not files:
            errors.append(f"{doc_type}: khong khop file nao trong ground-truth.csv")
            continue
        for name in files:
            if name in seen:
                errors.append(f"{name}: thuoc ca {seen[name]} va {doc_type}")
            seen[name] = doc_type

        aliases = [q["alias"] for q in spec["queries"]]
        dupes = {a for a in aliases if aliases.count(a) > 1}
        if dupes:
            errors.append(f"{doc_type}: alias trung {sorted(dupes)}")

        max_page = max(gt_pages[f] for f in files)
        # Mode do loai file quyet dinh, khong do document_type: file chi gom PDF
        # thi di async (30 query/trang), co anh thi phai chiu han muc sync (15).
        all_pdf = all(Path(n).suffix.lower() == ".pdf" for n in files)
        limit = limits[
            "max_queries_per_page_async" if all_pdf
            else "max_queries_per_page_sync"
        ]
        if len(aliases) > limit:
            errors.append(
                f"{doc_type}: {len(aliases)} query > {limit} (toi da {max_page} trang)"
            )

        csv_fields = set().union(*(gt_fields[f] for f in files))
        config_fields = {q["field"] for q in spec["queries"]}
        missing = csv_fields - config_fields
        extra = config_fields - csv_fields
        if missing:
            errors.append(f"{doc_type}: CSV co field chua co query: {sorted(missing)}")
        if extra:
            errors.append(f"{doc_type}: query tro toi field khong co trong CSV: {sorted(extra)}")

        print(
            f"{doc_type:20} files={len(files):2} pages<={max_page} "
            f"queries={len(aliases):2}/{limit} fields={len(config_fields)}"
        )

    uncovered = set(gt_fields) - set(seen)
    if uncovered:
        errors.append(f"file trong CSV chua gan loai: {sorted(uncovered)}")

    print(f"\nTong: {len(gt_fields)} file, {gt_rows} dong ground truth")
    if errors:
        print("\nLOI:")
        for err in errors:
            print(" -", err)
        return 1
    print("OK: query config phu du field, alias duy nhat, khong vuot han muc.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
