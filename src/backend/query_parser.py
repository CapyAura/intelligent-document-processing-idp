"""Tach cau tra loi QUERY/QUERY_RESULT tu block cua Amazon Textract.

parse_queries(blocks, aliases) -> {alias: {"value": str | None, "confidence": float | None}}

Hai dinh dang block duoc nhan:
- API that: block QUERY co Relationships toi QUERY_RESULT, QUERY_RESULT co Relationships
  toi cac WORD chua cau tra loi.
- Ban export tu console: khong co Relationships, QUERY_RESULT da co san Text; ghep QUERY
  voi QUERY_RESULT theo thu tu cung trang.
"""
import re


def _norm(alias):
    return re.sub(r"\s+", " ", str(alias)).strip().upper()


def _answer_text(result, by_id):
    parts = []
    for rel in result.get("Relationships") or []:
        for rid in rel.get("Ids") or []:
            word = by_id.get(rid)
            if word and word.get("BlockType") != "QUERY_RESULT" and word.get("Text"):
                parts.append(word["Text"])
    if parts:
        return " ".join(parts).strip()
    return (result.get("Text") or "").strip()


def _pair_results(query_blocks, result_blocks, by_id):
    """Tra ve {query_id: result_block}."""
    result_by_id = {r["Id"]: r for r in result_blocks if r.get("Id")}
    query_by_id = {q["Id"]: q for q in query_blocks if q.get("Id")}
    pairs = {}
    used_results = set()

    for q in query_blocks:
        for rel in q.get("Relationships") or []:
            for rid in rel.get("Ids") or []:
                if rid in result_by_id and q["Id"] not in pairs:
                    pairs[q["Id"]] = result_by_id[rid]
                    used_results.add(rid)
    for r in result_blocks:
        if r["Id"] in used_results:
            continue
        for rel in r.get("Relationships") or []:
            for rid in rel.get("Ids") or []:
                if rid in query_by_id and rid not in pairs:
                    pairs[rid] = r
                    used_results.add(r["Id"])

    # Fallback cho ban export console: ghep theo thu tu trong cung mot trang.
    free_q = [q for q in query_blocks if q["Id"] not in pairs]
    free_r = [r for r in result_blocks if r["Id"] not in used_results]
    pages = sorted({q.get("Page", 0) for q in free_q} | {r.get("Page", 0) for r in free_r})
    for page in pages:
        qs = [q for q in free_q if q.get("Page", 0) == page]
        rs = [r for r in free_r if r.get("Page", 0) == page]
        for q, r in zip(qs, rs):
            pairs[q["Id"]] = r
    return pairs


def parse_queries(blocks, aliases):
    by_id = {b["Id"]: b for b in blocks if b.get("Id")}
    query_blocks = [b for b in blocks if b.get("BlockType") == "QUERY"]
    result_blocks = [b for b in blocks if b.get("BlockType") == "QUERY_RESULT"]
    pairs = _pair_results(query_blocks, result_blocks, by_id)

    best = {}
    for q in query_blocks:
        query = q.get("Query") or {}
        alias = _norm(query.get("Alias", ""))
        if not alias:
            continue
        result = pairs.get(q["Id"])
        if result is None:
            continue
        text = _answer_text(result, by_id)
        if not text:
            continue  # khong tim thay -> giu cap null/null
        confidence = float(result.get("Confidence") or 0)
        page = q.get("Page") or result.get("Page") or 0
        cur = best.get(alias)
        if cur is None or confidence > cur["confidence"] or (
            confidence == cur["confidence"] and page < cur["page"]
        ):
            best[alias] = {"value": text, "confidence": confidence, "page": page}

    out = {}
    for alias in aliases:
        hit = best.get(_norm(alias))
        if hit:
            out[alias] = {"value": hit["value"], "confidence": hit["confidence"]}
        else:
            out[alias] = {"value": None, "confidence": None}
    return out
