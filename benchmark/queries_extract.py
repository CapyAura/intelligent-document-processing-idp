"""Trich cau tra loi Queries tu Blocks cua Textract theo protocol muc 6.1.

Khong dung fallback ghep theo thu tu trang cua ban export console. Khong doi
confidence 0 cho truong hop Trong. Khong goi AWS.
"""
import re
import statistics
from collections import defaultdict

from align_ground_truth import normalize

LABELS = ("correct", "wrong", "blank")
CONFIDENCE_THRESHOLD = 80


def norm_alias(value):
    """Cung phep chuan hoa _norm cua src/backend/query_parser.py."""
    return re.sub(r"\s+", " ", str(value or "")).strip().upper()


def _child_text(result, by_id):
    """Noi Text cac block con CHILD theo dung thu tu Ids; bo QUERY_RESULT."""
    parts = []
    for rel in result.get("Relationships") or []:
        if rel.get("Type") != "CHILD":
            continue
        for rid in rel.get("Ids") or []:
            child = by_id.get(rid)
            if child and child.get("BlockType") != "QUERY_RESULT" and child.get("Text"):
                parts.append(child["Text"])
    if parts:
        return " ".join(parts).strip()
    return (result.get("Text") or "").strip()


def _rank(rec):
    """Thu tu uu tien khi mot alias co nhieu ket qua: confidence cao nhat, hoa thi trang nho nhat."""
    conf = rec["confidence"]
    score = conf if conf is not None else float("-inf")
    return (-score, rec["page"] or 0)


def _empty_record(alias, query_text, query_block_id, page):
    return {
        "alias": alias,
        "query_text": query_text,
        "query_block_id": query_block_id,
        "result_block_id": "",
        "answer_raw": "",
        "answer_normalized": "",
        "confidence": None,
        "page": page,
    }


def _fill_from_result(rec, result, by_id, warn):
    rec["result_block_id"] = result.get("Id") or ""
    answer_raw = _child_text(result, by_id)
    answer_normalized = normalize(answer_raw)
    if not answer_normalized:
        # Trong: value null, confidence null, ke ca khi raw co Confidence.
        return
    rec["answer_raw"] = answer_raw
    rec["answer_normalized"] = answer_normalized
    conf = result.get("Confidence")
    if conf is None:
        warn("missing_confidence", rec["result_block_id"],
             f"QUERY_RESULT co text nhung thieu Confidence (alias {rec['alias']})")
        return
    try:
        value = float(conf)
    except (TypeError, ValueError):
        warn("confidence_not_numeric", rec["result_block_id"],
             f"Confidence khong phai so: {conf!r} (alias {rec['alias']})")
        return
    if value < 0 or value > 100:
        warn("confidence_out_of_range", rec["result_block_id"],
             f"Confidence {conf} ngoai thang 0-100 (alias {rec['alias']})")
    rec["confidence"] = value


def extract_queries(blocks, file_label="", expected_aliases=None):
    """Tra ve (answers, warnings, stats).

    answers: {alias_norm: record}. Alias khong co ket qua van co record Trong
    (answer_raw "", answer_normalized "", confidence None).
    expected_aliases: tap alias (da chuan hoa) cua config cho loai tai lieu;
    dung de canh bao alias thieu block QUERY hoac alias la.
    """
    by_id = {b["Id"]: b for b in blocks if b.get("Id")}
    queries = [b for b in blocks if b.get("BlockType") == "QUERY"]
    results = [b for b in blocks if b.get("BlockType") == "QUERY_RESULT"]
    result_by_id = {r["Id"]: r for r in results if r.get("Id")}
    query_by_id = {q["Id"]: q for q in queries if q.get("Id")}
    warnings = []

    def warn(kind, block_id, detail):
        warnings.append({"file": file_label, "kind": kind, "block_id": block_id or "", "detail": detail})

    # Buoc 3: ghep cap hai chieu qua Relationships, khong fallback thu tu trang.
    pairs = {}
    used_results = set()
    for q in queries:
        qid = q.get("Id")
        if not qid:
            continue
        for rel in q.get("Relationships") or []:
            for rid in rel.get("Ids") or []:
                if rid in result_by_id:
                    if qid in pairs:
                        continue
                    if rid in used_results:
                        warn("duplicate_result_reference", qid,
                             f"QUERY_RESULT {rid} da thuoc QUERY khac; QUERY nay khong nhan ket qua")
                        continue
                    pairs[qid] = result_by_id[rid]
                    used_results.add(rid)
                elif rid not in by_id:
                    warn("dangling_relationship", qid,
                         f"Relationship tro toi Id khong co trong raw: {rid}")
    for r in results:
        rid = r.get("Id")
        if not rid or rid in used_results:
            continue
        for rel in r.get("Relationships") or []:
            for qid in rel.get("Ids") or []:
                if qid in query_by_id and qid not in pairs and rid not in used_results:
                    pairs[qid] = r
                    used_results.add(rid)

    unpaired = [r for r in results if r.get("Id") and r["Id"] not in used_results]
    any_rel = any((q.get("Relationships") or []) for q in queries) or any(
        (r.get("Relationships") or []) for r in results
    )
    no_rel_raw = bool(queries and results and not pairs and not any_rel)
    if no_rel_raw:
        warn("no_relationships_in_raw", "",
             f"{len(queries)} QUERY va {len(results)} QUERY_RESULT deu khong co Relationships; "
             "khong ghep cap, khong doan theo thu tu")
    else:
        for r in unpaired:
            warn("unpaired_query_result", r["Id"],
                 "QUERY_RESULT khong duoc QUERY nao tro toi; khong ghep theo thu tu")

    candidates = defaultdict(list)
    seen_aliases = set()
    for q in queries:
        qid = q.get("Id") or ""
        query = q.get("Query") or {}
        alias = norm_alias(query.get("Alias", ""))
        if not alias:
            warn("missing_alias", qid, "QUERY khong co Query.Alias")
            continue
        seen_aliases.add(alias)
        result = pairs.get(qid)
        page = q.get("Page") or (result.get("Page") if result else None) or 0
        rec = _empty_record(alias, str(query.get("Text") or ""), qid, page)
        if result is not None:
            _fill_from_result(rec, result, by_id, warn)
        candidates[alias].append(rec)

    if expected_aliases is not None:
        for alias in sorted(set(expected_aliases) - seen_aliases):
            warn("missing_query_block", "", f"alias {alias} co trong config nhung raw khong co block QUERY")
        for alias in sorted(seen_aliases - set(expected_aliases)):
            warn("unexpected_alias", "", f"alias {alias} co trong raw nhung khong co trong config cua loai tai lieu")

    answers = {}
    for alias, recs in candidates.items():
        answered = [r for r in recs if r["answer_normalized"]]
        pool = answered or recs
        best = pool[0]
        for rec in pool[1:]:
            if _rank(rec) < _rank(best):
                best = rec
        answers[alias] = best
    stats = {
        "query_blocks": len(queries),
        "result_blocks": len(results),
        "pairs": len(pairs),
        "unpaired_results": len(unpaired),
    }
    return answers, warnings, stats


def classify(answer_normalized, gt_normalized, comparison_mode):
    """Dung/Sai/Trong theo protocol muc 5."""
    if not answer_normalized or not answer_normalized.strip():
        return "blank"
    if comparison_mode == "casefold":
        return "correct" if answer_normalized.casefold() == gt_normalized.casefold() else "wrong"
    if comparison_mode == "exact_case":
        return "correct" if answer_normalized == gt_normalized else "wrong"
    raise ValueError(f"comparison_mode khong hop le: {comparison_mode}")


def _mean(values):
    return statistics.mean(values) if values else None


def _median(values):
    return statistics.median(values) if values else None


def confidence_stats(slot_rows, threshold=CONFIDENCE_THRESHOLD):
    """Thong ke confidence theo protocol muc 8 tren cac slot da cho diem."""
    scored = [r for r in slot_rows if r["label"] in ("correct", "wrong")]
    with_conf = [r for r in scored if r["confidence"] is not None]
    correct = [r["confidence"] for r in with_conf if r["label"] == "correct"]
    wrong = [r["confidence"] for r in with_conf if r["label"] == "wrong"]
    wrong_high = [c for c in wrong if c >= threshold]
    correct_low = [c for c in correct if c < threshold]
    all_conf = [r["confidence"] for r in with_conf]
    return {
        "threshold": threshold,
        "n": len(with_conf),
        "answered_without_confidence": len(scored) - len(with_conf),
        "n_correct": len(correct),
        "n_wrong": len(wrong),
        "sum_correct": sum(correct) if correct else None,
        "sum_wrong": sum(wrong) if wrong else None,
        "sum_all": sum(all_conf) if all_conf else None,
        "mean_correct": _mean(correct),
        "median_correct": _median(correct),
        "mean_wrong": _mean(wrong),
        "median_wrong": _median(wrong),
        "false_high_num": len(wrong_high),
        "false_high_den": len(wrong),
        "missed_low_num": len(correct_low),
        "missed_low_den": len(correct),
        "mean_all": _mean(all_conf),
        "median_all": _median(all_conf),
        "min_all": min(all_conf) if all_conf else None,
        "max_all": max(all_conf) if all_conf else None,
    }
