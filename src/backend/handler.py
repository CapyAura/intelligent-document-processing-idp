"""Lambda API cho IDP: ba route bat buoc trong docs/architecture/api-contract.md.

Chay tren Python 3.12 voi boto3 co san trong runtime. query-config.json nam canh
file nay trong goi zip (src/backend/build.py chep vao).
"""
import base64
import json
import os
import re
import time
import traceback
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from query_parser import parse_queries

TABLE_NAME = os.environ.get("TABLE_NAME", "idp-documents")
DOCS_BUCKET = os.environ.get("DOCS_BUCKET", "")
# Lambda Proxy Integration chuyển nguyên response của Lambda ra browser, API Gateway
# không tự thêm header CORS. Mặc định "*" vì API không dùng cookie/credential,
# xác thực thật nằm ở presigned URL. Account nào có origin cố định thì đặt env.
ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")
MAX_UPLOAD_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES") or 5242880)
LOW_CONFIDENCE_THRESHOLD = int(os.environ.get("LOW_CONFIDENCE_THRESHOLD") or 80)

PRESIGN_EXPIRES = 900
LEASE_SECONDS = 60
INTERRUPTED_AFTER = 15 * 60
TEXTRACT_TIMEOUT_AFTER = 30 * 60

EXT_BY_TYPE = {"image/png": "png", "image/jpeg": "jpg", "application/pdf": "pdf"}
MODE_BY_TYPE = {"image/png": "sync", "image/jpeg": "sync", "application/pdf": "async"}

THROTTLE_CODES = {
    "ThrottlingException",
    "Throttling",
    "ProvisionedThroughputExceededException",
    "RequestLimitExceeded",
    "TooManyRequestsException",
    "SlowDown",
}

MSG_BAD_BODY = "Body không đọc được"
MSG_UNSUPPORTED = "Chỉ hỗ trợ file PDF, PNG hoặc JPEG"
MSG_NOT_FOUND = "Không tìm thấy tài liệu"
MSG_CONFLICT = "Tài liệu đang được phân tích"
MSG_THROTTLED = "Hệ thống đang bận, vui lòng thử lại sau"
MSG_INTERNAL = "Lỗi hệ thống, vui lòng thử lại sau"
MSG_TEXTRACT_FAILED = "Textract không đọc được tài liệu"

_QUERY_CONFIG = json.loads(
    (Path(__file__).resolve().parent / "query-config.json").read_text(encoding="utf-8")
)
_DOC_TYPES = _QUERY_CONFIG["document_types"]
_MAX_QUERIES_SYNC = int(_QUERY_CONFIG["limits"]["max_queries_per_page_sync"])

_clients = {}


def _client(name):
    if name not in _clients:
        if name == "s3":
            _clients[name] = boto3.client("s3", config=Config(signature_version="s3v4"))
        else:
            _clients[name] = boto3.client(name)
    return _clients[name]


def _table():
    if "table" not in _clients:
        _clients["table"] = boto3.resource("dynamodb").Table(TABLE_NAME)
    return _clients["table"]


class AppError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def _now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _log(level, step, doc_id=None, **fields):
    line = {"level": level, "step": step, "ts": _now_iso()}
    if doc_id:
        line["docId"] = doc_id
    line.update(fields)
    print(json.dumps(line, ensure_ascii=False, default=str), flush=True)


def _json(status, body):
    # ponytail: chỉ Allow-Origin, không Allow-Methods/Allow-Headers. Hai header kia chỉ
    # cần trên preflight OPTIONS, mà OPTIONS trả từ MOCK integration ở API Gateway
    # (api-contract.md muc CORS), không đi qua Lambda.
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json; charset=utf-8",
            "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
        },
        "body": json.dumps(body, ensure_ascii=False, default=str),
    }


def _error(status, code, message):
    return _json(status, {"error": {"code": code, "message": message}})


def _num(value):
    if value is None:
        return None
    try:
        if float(value).is_integer():
            return int(value)
    except (TypeError, ValueError):
        return value
    return float(value)


def _to_dynamo(value):
    """DynamoDB resource khong nhan float; confidence cua Textract la float."""
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: _to_dynamo(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_dynamo(v) for v in value]
    return value


def _body(event):
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        try:
            raw = base64.b64decode(raw).decode("utf-8")
        except Exception:
            raise AppError(400, "BAD_REQUEST", MSG_BAD_BODY)
    if not raw.strip():
        return {}
    try:
        body = json.loads(raw)
    except ValueError:
        raise AppError(400, "BAD_REQUEST", "Body không phải JSON hợp lệ")
    if not isinstance(body, dict):
        raise AppError(400, "BAD_REQUEST", "Body phải là JSON object")
    return body


def _path(event):
    path = event.get("path") or event.get("rawPath") or ""
    return re.sub(r"^/(?:prod|dev|test)(?=/)", "", path)


def _method(event):
    ctx = event.get("requestContext") or {}
    return (event.get("httpMethod") or (ctx.get("http") or {}).get("method") or "").upper()


def _doc_id_from_path(path):
    m = re.fullmatch(r"/documents/([^/]+)(?:/analyze)?", path or "")
    return m.group(1) if m else None


def _queries_for(doc_type):
    return [{"Text": q["text"], "Alias": q["alias"]} for q in _DOC_TYPES[doc_type]["queries"]]


def _aliases_for(doc_type):
    return [q["alias"] for q in _DOC_TYPES[doc_type]["queries"]]


def _get_item(table, doc_id):
    return table.get_item(Key={"docId": doc_id}, ConsistentRead=True).get("Item")


def _public_view(item):
    status = item.get("status")
    view = {
        "docId": item.get("docId"),
        "documentType": item.get("documentType"),
        "mode": item.get("mode"),
        "status": status,
        "createdAt": item.get("createdAt"),
        "updatedAt": item.get("updatedAt"),
    }
    if "pageCount" in item:
        view["pageCount"] = _num(item["pageCount"])
    view["lowConfidenceThreshold"] = LOW_CONFIDENCE_THRESHOLD
    if status == "DONE" and isinstance(item.get("fields"), dict):
        view["fields"] = {
            alias: {"value": f.get("value"), "confidence": _num(f.get("confidence"))}
            for alias, f in item["fields"].items()
        }
    else:
        view["fields"] = None
    err = item.get("error")
    view["error"] = {"code": err.get("code"), "message": err.get("message")} if err else None
    return view


def _set_failed(table, doc_id, code, message, started=None, job_id=None):
    """Ghi FAILED. started/job_id != None thi chi ghi khi item con dung lan analyze do."""
    values = {
        ":failed": "FAILED",
        ":err": {"code": code, "message": message},
        ":u": _now_iso(),
    }
    conditions = []
    if started is not None:
        conditions.append("analyzeStartedAt = :started")
        values[":started"] = started
    if job_id is not None:
        conditions.append("jobId = :job")
        values[":job"] = job_id
    kwargs = dict(
        Key={"docId": doc_id},
        UpdateExpression="SET #s = :failed, #e = :err, updatedAt = :u REMOVE jobId, lockUntil",
        ExpressionAttributeNames={"#s": "status", "#e": "error"},
        ExpressionAttributeValues=values,
    )
    if conditions:
        kwargs["ConditionExpression"] = "#s = :analyzing AND " + " AND ".join(conditions)
        values[":analyzing"] = "ANALYZING"
    try:
        table.update_item(**kwargs)
        _log("INFO", "fail.marked", doc_id, code=code)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return False
        raise


def _create_document(event):
    body = _body(event)
    filename = body.get("filename")
    content_type = body.get("contentType")
    doc_type = body.get("documentType")
    if not all(isinstance(v, str) and v.strip() for v in (filename, content_type, doc_type)):
        raise AppError(400, "BAD_REQUEST", "Thiếu trường bắt buộc: filename, contentType, documentType")
    content_type = content_type.strip().lower()
    doc_type = doc_type.strip()
    if content_type not in EXT_BY_TYPE:
        raise AppError(415, "UNSUPPORTED_TYPE", MSG_UNSUPPORTED)
    if doc_type not in _DOC_TYPES:
        raise AppError(400, "BAD_REQUEST", "documentType không hợp lệ")

    doc_id = str(uuid.uuid4())
    ext = os.path.splitext(filename.strip())[1].lower().lstrip(".")
    if not re.fullmatch(r"[a-z0-9]{1,8}", ext):
        ext = EXT_BY_TYPE[content_type]
    key = f"uploads/{doc_id}.{ext}"
    mode = MODE_BY_TYPE[content_type]
    now = _now_iso()
    _table().put_item(
        Item={
            "docId": doc_id,
            "filename": filename.strip(),
            "documentType": doc_type,
            "contentType": content_type,
            "mode": mode,
            "status": "CREATED",
            "createdAt": now,
            "updatedAt": now,
            "s3Key": key,
        }
    )
    _log("INFO", "create.put_item", doc_id, documentType=doc_type, mode=mode, key=key)

    url = _client("s3").generate_presigned_url(
        "put_object",
        Params={"Bucket": DOCS_BUCKET, "Key": key, "ContentType": content_type},
        ExpiresIn=PRESIGN_EXPIRES,
    )
    _log("INFO", "create.presign", doc_id)
    return _json(
        201,
        {
            "docId": doc_id,
            "documentType": doc_type,
            "mode": mode,
            "status": "CREATED",
            "uploadUrl": url,
            "uploadMethod": "PUT",
            "uploadHeaders": {"Content-Type": content_type},
            "expiresIn": PRESIGN_EXPIRES,
            "maxUploadBytes": MAX_UPLOAD_BYTES,
        },
    )


def _analyze_document(doc_id):
    table = _table()
    item = _get_item(table, doc_id)
    if item is None:
        raise AppError(404, "NOT_FOUND", MSG_NOT_FOUND)

    key = item["s3Key"]
    try:
        head = _client("s3").head_object(Bucket=DOCS_BUCKET, Key=key)
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            _log("WARN", "analyze.head", doc_id, found=False, key=key)
            raise AppError(400, "UPLOAD_NOT_FOUND", "Chưa tìm thấy file tải lên S3")
        raise

    obj_type = (head.get("ContentType") or "").split(";")[0].strip().lower()
    if obj_type != item["contentType"]:
        _log("WARN", "analyze.head", doc_id, reason="type", expected=item["contentType"], actual=obj_type)
        raise AppError(415, "UNSUPPORTED_TYPE", MSG_UNSUPPORTED)
    if head.get("ContentLength", 0) > MAX_UPLOAD_BYTES:
        _log("WARN", "analyze.head", doc_id, reason="size", bytes=head.get("ContentLength"))
        raise AppError(413, "FILE_TOO_LARGE", "File vượt quá giới hạn 5 MB")

    is_sync = item["contentType"] in ("image/png", "image/jpeg")
    queries = _queries_for(item["documentType"])
    # ponytail: ảnh sync tối đa 15 query; loại giấy tờ nhiều trường hơn phải tải PDF.
    if is_sync and len(queries) > _MAX_QUERIES_SYNC:
        raise AppError(
            400,
            "BAD_REQUEST",
            "Loại giấy tờ này có quá nhiều trường để phân tích từ ảnh, hãy tải file PDF",
        )

    now_iso = _now_iso()
    etag = str(head.get("ETag", "")).strip('"')
    try:
        table.update_item(
            Key={"docId": doc_id},
            UpdateExpression=(
                "SET #s = :analyzing, analyzeStartedAt = :started, etag = :etag, updatedAt = :u "
                "REMOVE jobId, lockUntil, #f, pageCount, #e"
            ),
            ConditionExpression="#s IN (:created, :done, :failed)",
            ExpressionAttributeNames={"#s": "status", "#f": "fields", "#e": "error"},
            ExpressionAttributeValues={
                ":analyzing": "ANALYZING",
                ":started": int(time.time()),
                ":etag": etag,
                ":u": now_iso,
                ":created": "CREATED",
                ":done": "DONE",
                ":failed": "FAILED",
            },
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise AppError(409, "CONFLICT", MSG_CONFLICT)
        raise
    _log("INFO", "analyze.claim", doc_id, mode=item["mode"], key=key, etag=etag)

    textract = _client("textract")
    document = {"S3Object": {"Bucket": DOCS_BUCKET, "Name": key}}

    if is_sync:
        try:
            resp = textract.analyze_document(
                Document=document, FeatureTypes=["QUERIES"], QueriesConfig={"Queries": queries}
            )
        except ClientError as e:
            code = e.response.get("Error", {}).get("Code")
            _log("ERROR", "analyze.textract", doc_id, mode="sync", code=code, detail=str(e))
            try:
                _set_failed(table, doc_id, "TEXTRACT_FAILED", MSG_TEXTRACT_FAILED)
            except Exception:
                _log("ERROR", "analyze.fail_mark", doc_id, detail=traceback.format_exc())
            raise AppError(500, "TEXTRACT_FAILED", MSG_TEXTRACT_FAILED)

        fields = parse_queries(resp.get("Blocks") or [], _aliases_for(item["documentType"]))
        page_count = int((resp.get("DocumentMetadata") or {}).get("Pages") or 1)
        table.update_item(
            Key={"docId": doc_id},
            UpdateExpression="SET #s = :done, #f = :fields, pageCount = :pc, updatedAt = :u",
            ExpressionAttributeNames={"#s": "status", "#f": "fields"},
            ExpressionAttributeValues={
                ":done": "DONE",
                ":fields": _to_dynamo(fields),
                ":pc": page_count,
                ":u": _now_iso(),
            },
        )
        _log("INFO", "analyze.sync.done", doc_id, pages=page_count, queries=len(queries))
        return _json(200, _public_view(_get_item(table, doc_id)))

    try:
        started = textract.start_document_analysis(
            DocumentLocation=document, FeatureTypes=["QUERIES"], QueriesConfig={"Queries": queries}
        )
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code")
        _log("ERROR", "analyze.textract", doc_id, mode="async", code=code, detail=str(e))
        try:
            _set_failed(table, doc_id, "TEXTRACT_FAILED", MSG_TEXTRACT_FAILED)
        except Exception:
            _log("ERROR", "analyze.fail_mark", doc_id, detail=traceback.format_exc())
        raise AppError(500, "INTERNAL", "Không khởi tạo được job Textract")

    job_id = started["JobId"]
    table.update_item(
        Key={"docId": doc_id},
        UpdateExpression="SET jobId = :j, updatedAt = :u",
        ExpressionAttributeValues={":j": job_id, ":u": _now_iso()},
    )
    _log("INFO", "analyze.async.started", doc_id, jobId=job_id, queries=len(queries))
    return _json(202, {"docId": doc_id, "status": "ANALYZING", "mode": "async"})


def _poll_job(table, doc_id, item, job_id, started, now):
    textract = _client("textract")
    try:
        resp = textract.get_document_analysis(JobId=job_id)
    except ClientError as e:
        code = e.response.get("Error", {}).get("Code")
        if code == "InvalidJobIdException":
            _log("ERROR", "get.poll", doc_id, jobId=job_id, code=code, detail=str(e))
            _set_failed(table, doc_id, "TEXTRACT_FAILED", MSG_TEXTRACT_FAILED, job_id=job_id)
            return _json(200, _public_view(_get_item(table, doc_id) or item))
        raise

    job_status = resp.get("JobStatus")
    _log("INFO", "get.poll", doc_id, jobId=job_id, jobStatus=job_status)

    if job_status == "IN_PROGRESS":
        if now - started > TEXTRACT_TIMEOUT_AFTER:
            _log("WARN", "get.timeout", doc_id, jobId=job_id, age=now - started)
            _set_failed(table, doc_id, "TEXTRACT_TIMEOUT", "Textract xử lý quá thời gian", job_id=job_id)
            item = _get_item(table, doc_id) or item
        return _json(200, _public_view(item))

    if job_status != "SUCCEEDED":
        # FAILED, PARTIAL_SUCCESS hoặc giá trị lạ: không có kết quả dùng được
        _log("ERROR", "get.poll", doc_id, jobId=job_id, jobStatus=job_status)
        _set_failed(table, doc_id, "TEXTRACT_FAILED", MSG_TEXTRACT_FAILED, job_id=job_id)
        return _json(200, _public_view(_get_item(table, doc_id) or item))

    blocks = list(resp.get("Blocks") or [])
    meta = resp.get("DocumentMetadata") or {}
    next_token = resp.get("NextToken")
    while next_token:
        page = textract.get_document_analysis(JobId=job_id, NextToken=next_token)
        blocks.extend(page.get("Blocks") or [])
        if page.get("DocumentMetadata"):
            meta = page["DocumentMetadata"]
        next_token = page.get("NextToken")

    raw = {"JobStatus": "SUCCEEDED", "DocumentMetadata": meta, "Blocks": blocks}
    try:
        _client("s3").put_object(
            Bucket=DOCS_BUCKET,
            Key=f"raw/{doc_id}.json",
            Body=json.dumps(raw, ensure_ascii=False).encode("utf-8"),
            ContentType="application/json",
        )
        _log("INFO", "get.raw", doc_id, blocks=len(blocks))
    except Exception:
        # Raw chỉ để mở lại lúc demo; kết quả đã có trong tay nên không chặn DONE.
        _log("WARN", "get.raw", doc_id, detail=traceback.format_exc())

    fields = parse_queries(blocks, _aliases_for(item["documentType"]))
    page_count = int(meta.get("Pages") or 0) or max((b.get("Page", 1) for b in blocks), default=1)
    try:
        table.update_item(
            Key={"docId": doc_id},
            UpdateExpression="SET #s = :done, #f = :fields, pageCount = :pc, updatedAt = :u REMOVE jobId",
            ConditionExpression="#s = :analyzing AND jobId = :job",
            ExpressionAttributeNames={"#s": "status", "#f": "fields"},
            ExpressionAttributeValues={
                ":done": "DONE",
                ":fields": _to_dynamo(fields),
                ":pc": page_count,
                ":u": _now_iso(),
                ":analyzing": "ANALYZING",
                ":job": job_id,
            },
        )
    except ClientError as e:
        if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
        _log("WARN", "get.done.stale", doc_id, jobId=job_id)
    _log("INFO", "get.done", doc_id, pages=page_count, blocks=len(blocks))
    return _json(200, _public_view(_get_item(table, doc_id) or item))


def _get_document(doc_id):
    table = _table()
    item = _get_item(table, doc_id)
    if item is None:
        raise AppError(404, "NOT_FOUND", MSG_NOT_FOUND)
    if item.get("status") != "ANALYZING":
        return _json(200, _public_view(item))

    now = int(time.time())
    started = int(item.get("analyzeStartedAt") or 0)

    if "jobId" not in item and "fields" not in item:
        if now - started > INTERRUPTED_AFTER:
            _log("INFO", "get.interrupted", doc_id, age=now - started)
            _set_failed(
                table, doc_id, "INTERRUPTED", "Lượt phân tích bị gián đoạn",
                started=item.get("analyzeStartedAt"),
            )
            item = _get_item(table, doc_id) or item
        return _json(200, _public_view(item))

    job_id = item.get("jobId")
    if not job_id:
        return _json(200, _public_view(item))

    # Xin lease 60s; không xin được nghĩa là một lượt GET khác đang hỏi Textract.
    try:
        table.update_item(
            Key={"docId": doc_id},
            UpdateExpression="SET lockUntil = :until",
            ConditionExpression=(
                "#s = :analyzing AND attribute_exists(jobId) "
                "AND (attribute_not_exists(lockUntil) OR lockUntil < :now)"
            ),
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":until": now + LEASE_SECONDS,
                ":now": now,
                ":analyzing": "ANALYZING",
            },
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            _log("INFO", "get.lease", doc_id, acquired=False)
            return _json(200, _public_view(_get_item(table, doc_id) or item))
        raise
    _log("INFO", "get.lease", doc_id, acquired=True)
    try:
        return _poll_job(table, doc_id, item, job_id, started, now)
    finally:
        try:
            table.update_item(
                Key={"docId": doc_id},
                UpdateExpression="REMOVE lockUntil",
                ConditionExpression="attribute_exists(lockUntil)",
            )
        except Exception:
            _log("WARN", "get.lease.release", doc_id, detail=traceback.format_exc())


def _dispatch(event):
    method = _method(event)
    path = _path(event)
    if method == "POST" and path == "/documents":
        return _create_document(event)
    m = re.fullmatch(r"/documents/([^/]+)/analyze", path)
    if method == "POST" and m:
        return _analyze_document(m.group(1))
    m = re.fullmatch(r"/documents/([^/]+)", path)
    if method == "GET" and m:
        return _get_document(m.group(1))
    raise AppError(404, "NOT_FOUND", "Không tìm thấy đường dẫn")


def lambda_handler(event, context):
    doc_id = _doc_id_from_path(_path(event))
    try:
        return _dispatch(event)
    except AppError as e:
        _log("WARN", "request.failed", doc_id, status=e.status, code=e.code)
        return _error(e.status, e.code, e.message)
    except ClientError as e:
        err = e.response.get("Error", {})
        code = err.get("Code", "")
        http = e.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
        if code in THROTTLE_CODES or http == 429:
            # Throttle của dịch vụ AWS (DynamoDB/S3/Textract) bên trong Lambda.
            # 429 do Lambda chạm concurrency 10 là lỗi API Gateway sinh trước khi vào handler,
            # không đi qua code này; muốn envelope riêng thì cấu hình Gateway Response ở API Gateway.
            _log("WARN", "request.throttled", doc_id, service_code=code, detail=str(e))
            return _error(429, "THROTTLED", MSG_THROTTLED)
        _log("ERROR", "request.failed", doc_id, code=code, detail=str(e), trace=traceback.format_exc())
        return _error(500, "INTERNAL", MSG_INTERNAL)
    except Exception:
        _log("ERROR", "request.failed", doc_id, detail=traceback.format_exc())
        return _error(500, "INTERNAL", MSG_INTERNAL)
