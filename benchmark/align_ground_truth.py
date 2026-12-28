"""Doi chieu samples/ground-truth.csv voi config/query-config.json.

Khong goi AWS, khong cache, khong retry. Chay: python benchmark/align_ground_truth.py
Thoat ma 1 neu so luong/thu tu field lech hoac du lieu GT bat thuong.
Them --self-check de chay thu nhanh truong hop lech (khong ghi file).
"""
import csv
import fnmatch
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "query-config.json"
GT_PATH = ROOT / "samples" / "ground-truth.csv"
SAMPLES_DIR = ROOT / "samples"
OUT_CSV = Path(__file__).resolve().parent / "gt-aligned.csv"
OUT_MD = Path(__file__).resolve().parent / "alias-mapping.md"

COLUMNS = [
    "file", "doc_type", "alias", "occurrence_index", "field", "page",
    "gt_raw", "gt_normalized", "comparison_mode", "scorable", "note",
]

# Slot da biet truoc la khong co dap an chuan. Phai khai bao tuong minh o day;
# script khong tu doan.
UNSCORABLE = {
    ("lease-agreement-01.pdf", "lessee_address"): (
        "GT chỉ có một dòng address (lessor); mẫu không có dòng địa chỉ lessee "
        "nên không có đáp án chuẩn cho lessee_address"
    ),
}

EXACT_CASE_FIELDS = {
    "academic_year", "account_number", "amount", "application_date", "class",
    "contract_number", "date_of_birth", "date_prepared", "delivery_date",
    "deposit", "end_date", "id_number", "issue_date", "leave_start_date",
    "monthly_rent", "monthly_salary", "phone", "phone_number", "signing_date",
    "start_date", "student_id", "tax_id", "total_contract_value",
    "total_goods_value", "voucher_number",
}

CASEFOLD_FIELDS = {
    "address", "authorized_representative", "business_name", "company_name",
    "contract_term", "contract_type", "current_department", "current_position",
    "department", "description", "delivery_address", "faculty", "full_name", "job_title",
    "number_of_leave_days", "payment_date", "payment_method",
    "permanent_address", "position", "probation_period", "reason",
    "rent_payment_date", "requested_department", "salary_payment_date",
    "workplace",
}

COMPARISON_MODE = {f: "exact_case" for f in EXACT_CASE_FIELDS}
COMPARISON_MODE.update({f: "casefold" for f in CASEFOLD_FIELDS})


def normalize(value):
    """NFKC + trim + gop khoang trang. Khong doi dau, ngay, so, tien, hoa/thuong."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", value)).strip()


def load_gt(path):
    errors = []
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != ["file", "page", "field", "value"]:
            return [], ["ground-truth.csv: header phai la file,page,field,value, "
                        f"dang thay {reader.fieldnames}"]
        for line_no, row in enumerate(reader, start=2):
            file_name = (row.get("file") or "").strip()
            field = (row.get("field") or "").strip()
            raw = row.get("value")
            if not file_name or not field or raw is None or not raw.strip():
                errors.append(f"ground-truth.csv dong {line_no}: file/field/value rong")
                continue
            try:
                page = int(row["page"])
            except (TypeError, ValueError):
                errors.append(f"ground-truth.csv dong {line_no}: page khong phai so nguyen")
                continue
            if page < 1:
                errors.append(f"ground-truth.csv dong {line_no}: page < 1")
                continue
            rows.append({"file": file_name, "page": page, "field": field, "raw": raw})
    return rows, errors


def resolve_doc_types(config, sample_files):
    mapping = {}
    errors = []
    for name in sample_files:
        hits = [
            dt for dt, spec in config["document_types"].items()
            if any(fnmatch.fnmatch(name, pattern) for pattern in spec["files"])
        ]
        if len(hits) != 1:
            errors.append(f"{name}: khop {len(hits)} loai tai lieu {hits}, can dung 1")
        else:
            mapping[name] = hits[0]
    return mapping, errors


def check_alignment(config, gt_rows, sample_files):
    """Tra ve (rows, errors). rows rong neu co loi."""
    errors = []
    doc_types, type_errors = resolve_doc_types(config, sample_files)
    errors.extend(type_errors)

    gt_by_file = defaultdict(list)
    for row in gt_rows:
        gt_by_file[row["file"]].append(row)

    for name in sorted(sample_files):
        if name not in gt_by_file:
            errors.append(f"{name}: co trong samples/ nhung khong co dong GT nao")
    for name in sorted(gt_by_file):
        if name not in doc_types:
            errors.append(f"{name}: co trong ground-truth.csv nhung khong co trong samples/ "
                          "hoac khong khop loai tai lieu")

    config_fields = {
        q["field"] for spec in config["document_types"].values()
        for q in spec["queries"]
    }
    gt_fields = {row["field"] for row in gt_rows}
    for field in sorted(gt_fields - set(COMPARISON_MODE)):
        errors.append(f"field {field}: co trong GT nhung thieu comparison_mode")
    for field in sorted(set(COMPARISON_MODE) - gt_fields):
        errors.append(f"field {field}: co comparison_mode nhung khong co trong GT")
    for field in sorted(gt_fields - config_fields):
        errors.append(f"field {field}: co trong GT nhung khong co trong query-config")
    for field in sorted(config_fields - gt_fields):
        errors.append(f"field {field}: co trong query-config nhung khong co trong GT")

    for (file_name, alias) in UNSCORABLE:
        spec = config["document_types"].get(doc_types.get(file_name, ""), {})
        aliases = {q["alias"] for q in spec.get("queries", [])}
        if file_name not in sample_files:
            errors.append(f"UNSCORABLE {file_name}/{alias}: file khong co trong samples/")
        elif alias not in aliases:
            errors.append(f"UNSCORABLE {file_name}/{alias}: khong co slot nay trong config")

    if errors:
        return [], errors

    out_rows = []
    for doc_type, spec in config["document_types"].items():
        files = sorted(name for name in doc_types if doc_types[name] == doc_type)
        if not files:
            errors.append(f"{doc_type}: khong co file nao trong samples/")
            continue
        queries = spec["queries"]
        occurrence = {}
        field_count = defaultdict(int)
        for q in queries:
            field_count[q["field"]] += 1
            occurrence[q["alias"]] = field_count[q["field"]]

        for name in files:
            gt = gt_by_file[name]
            scorable_queries = [
                q for q in queries if (name, q["alias"]) not in UNSCORABLE
            ]
            if len(scorable_queries) != len(gt):
                errors.append(
                    f"{name} ({doc_type}): config co {len(scorable_queries)} slot cham duoc "
                    f"nhung GT co {len(gt)} dong (tong config {len(queries)})"
                )
                continue
            file_ok = True
            for pos, (q, g) in enumerate(zip(scorable_queries, gt), start=1):
                if q["field"] != g["field"]:
                    errors.append(
                        f"{name} ({doc_type}) vi tri {pos}: config alias {q['alias']} "
                        f"field {q['field']} != GT field {g['field']} (page {g['page']})"
                    )
                    file_ok = False
            if not file_ok:
                continue

            for q in queries:
                key = (name, q["alias"])
                if key in UNSCORABLE:
                    out_rows.append({
                        "file": name,
                        "doc_type": doc_type,
                        "alias": q["alias"],
                        "occurrence_index": occurrence[q["alias"]],
                        "field": q["field"],
                        "page": "",
                        "gt_raw": "",
                        "gt_normalized": "",
                        "comparison_mode": COMPARISON_MODE[q["field"]],
                        "scorable": "no",
                        "note": UNSCORABLE[key],
                    })
                    continue
                g = gt.pop(0)
                out_rows.append({
                    "file": name,
                    "doc_type": doc_type,
                    "alias": q["alias"],
                    "occurrence_index": occurrence[q["alias"]],
                    "field": q["field"],
                    "page": g["page"],
                    "gt_raw": g["raw"],
                    "gt_normalized": normalize(g["raw"]),
                    "comparison_mode": COMPARISON_MODE[q["field"]],
                    "scorable": "yes",
                    "note": "",
                })

    if errors:
        return [], errors
    return out_rows, []


def find_review_items(rows):
    """Cac cap/dong can nguoi ra: raw khac normalized, hoac chi khac hoa/thuong/khoang trang."""
    changed = [
        (r["file"], r["field"], r["gt_raw"])
        for r in rows
        if r["scorable"] == "yes" and r["gt_raw"] != r["gt_normalized"]
    ]
    by_field = defaultdict(list)
    for r in rows:
        if r["scorable"] == "yes":
            by_field[r["field"]].append(r["gt_raw"])
    near = []
    for field in sorted(by_field):
        vals = sorted(set(by_field[field]))
        for i, a in enumerate(vals):
            for b in vals[i + 1:]:
                if normalize(a).casefold() == normalize(b).casefold():
                    near.append((field, a, b))
    return changed, near


def write_csv(rows, path):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def md_cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def write_alias_mapping(rows, path):
    counts = defaultdict(int)
    for r in rows:
        if r["scorable"] == "yes":
            counts[(r["file"], r["field"])] += 1
    dup_rows = [
        r for r in rows
        if r["scorable"] == "yes" and counts[(r["file"], r["field"])] >= 2
    ]
    groups = sorted({(r["file"], r["field"]) for r in dup_rows})
    files = sorted({f for f, _ in groups})
    types = sorted({r["doc_type"] for r in dup_rows})
    identical = []
    for file_name, field in groups:
        vals = [r["gt_raw"] for r in dup_rows
                if r["file"] == file_name and r["field"] == field]
        if len({normalize(v).casefold() for v in vals}) == 1:
            identical.append((file_name, field, vals[0]))

    unscorable = [r for r in rows if r["scorable"] == "no"]

    lines = [
        "# Alias mapping cho các field trùng tên",
        "",
        "File sinh từ `benchmark/align_ground_truth.py`. Mỗi nhóm (file, field) dưới đây",
        "có từ 2 alias trở lên trong `config/query-config.json`. Quy tắc: lần xuất hiện thứ k",
        "của field đó trong các dòng GT của file ứng với alias thứ k cùng field trong config.",
        "Bảng này để người rà đối chiếu alias với đúng người/bên trong từng nhóm.",
        "",
        f"Tổng: {len(groups)} nhóm (file, field), {len(files)} file, "
        f"{len(types)} loại tài liệu ({', '.join(types)}), {len(dup_rows)} slot.",
        "",
        "| File | Loại | Field | Lần | Alias | Trang | GT |",
        "|---|---|---|---:|---|---:|---|",
    ]
    for r in dup_rows:
        lines.append(
            f"| {md_cell(r['file'])} | {md_cell(r['doc_type'])} | {md_cell(r['field'])} | "
            f"{r['occurrence_index']} | {md_cell(r['alias'])} | {r['page']} | "
            f"{md_cell(r['gt_raw'])} |"
        )
    lines.append("")
    if identical:
        lines.append("Nhóm trùng có giá trị giống hệt nhau giữa các lần xuất hiện:")
        lines.append("")
        for file_name, field, value in identical:
            lines.append(f"- `{file_name}` / `{field}`: 2 lần cùng mang `{value}`. "
                         "Vẫn map theo thứ tự xuất hiện; không thể phân biệt alias nào là lần nào "
                         "chỉ dựa vào giá trị, nhưng hai alias cùng field nên chấm theo multiset.")
        lines.append("")
    if unscorable:
        lines.append("## Ngoại lệ không chấm được")
        lines.append("")
        lines.append("| File | Loại | Alias | Field | Lần | Lý do |")
        lines.append("|---|---|---|---|---:|---|")
        for r in unscorable:
            lines.append(
                f"| {md_cell(r['file'])} | {md_cell(r['doc_type'])} | {md_cell(r['alias'])} | "
                f"{md_cell(r['field'])} | {r['occurrence_index']} | {md_cell(r['note'])} |"
            )
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def summarize(rows):
    slots = len(rows)
    excluded = sum(1 for r in rows if r["scorable"] == "no")
    scorable = slots - excluded
    groups = defaultdict(int)
    for r in rows:
        if r["scorable"] == "yes":
            groups[(r["file"], r["field"])] += 1
    dup_groups = {k: v for k, v in groups.items() if v >= 2}
    dup_files = sorted({f for f, _ in dup_groups})
    dup_types = sorted({r["doc_type"] for r in rows
                        if r["scorable"] == "yes" and (r["file"], r["field"]) in dup_groups})
    return slots, excluded, scorable, dup_groups, dup_files, dup_types


def self_check(config, gt_rows, sample_files):
    rows, errors = check_alignment(config, gt_rows, sample_files)
    if errors or len(rows) != 320:
        raise SystemExit(f"self-check: du lieu that khong sach: {errors[:3]}")
    broken = [dict(r) for r in gt_rows]
    file_name = next(r["file"] for r in broken if r["file"] == "service-contract-01.pdf")
    idx = [i for i, r in enumerate(broken) if r["file"] == file_name]
    a = broken[idx[0]]
    b = broken[idx[-1]]
    if a["field"] == b["field"]:
        raise SystemExit("self-check: khong tim duoc 2 field khac nhau de hoan doi")
    a["field"], b["field"] = b["field"], a["field"]
    bad_rows, bad_errors = check_alignment(config, broken, sample_files)
    if bad_rows or not bad_errors:
        raise SystemExit("self-check: hoan doi field khong bi phat hien")
    print("self-check ok: du lieu that 320/1/319; hoan doi field bao loi ngay")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    gt_rows, gt_errors = load_gt(GT_PATH)
    sample_files = sorted(
        p.name for p in SAMPLES_DIR.iterdir()
        if p.suffix.lower() in {".pdf", ".jpg", ".jpeg", ".png"}
    )

    if "--self-check" in sys.argv[1:]:
        if gt_errors:
            raise SystemExit("self-check: GT loi: " + "; ".join(gt_errors[:3]))
        self_check(config, gt_rows, sample_files)
        return

    errors = list(gt_errors)
    rows, align_errors = ([], [])
    if not gt_errors:
        rows, align_errors = check_alignment(config, gt_rows, sample_files)
    errors.extend(align_errors)
    if errors:
        print("LECH, khong xuat file:", file=sys.stderr)
        for err in errors:
            print(" -", err, file=sys.stderr)
        raise SystemExit(1)

    slots, excluded, scorable, dup_groups, dup_files, dup_types = summarize(rows)
    if slots - excluded != scorable or scorable < 1:
        raise SystemExit("loi noi bo: dem slot sai")
    changed, near = find_review_items(rows)
    write_csv(rows, OUT_CSV)
    write_alias_mapping(rows, OUT_MD)

    print(f"{slots} slot cấu hình, {excluded} excluded, {scorable} chấm được")
    print(f"Đã ghi {OUT_CSV.relative_to(ROOT)} ({len(rows)} dòng) và "
          f"{OUT_MD.relative_to(ROOT)}")
    print(f"Trùng tên: {len(dup_groups)} nhóm (file, field), {len(dup_files)} file, "
          f"{len(dup_types)} loại ({', '.join(dup_types)})")
    print(f"Raw khác normalized: {len(changed)} dòng")
    if near:
        print(f"Cần rà: {len(near)} cặp giá trị GT chỉ khác hoa/thường hoặc khoảng trắng:")
        for field, a, b in near:
            print(f" - {field}: {a!r} <-> {b!r}")
    else:
        print("Cần rà: không có cặp giá trị GT nào chỉ khác hoa/thường hoặc khoảng trắng")


if __name__ == "__main__":
    main()
