"""Ham dung chung cho cac script goi AWS Textract cua benchmark (Task 2).

Khong retry: Config(retries={"max_attempts": 0, "mode": "standard"}) cho
total_max_attempts = 1 (xem botocore/args.py: client config max_attempts la so
lan retry, cong them 1 cho lan goi dau). Preflight STS/S3 chay truoc moi loi goi
Textract de khong dot credit khi credential het han.
"""
import os
import sys
from datetime import datetime, timezone

import boto3
from botocore.config import Config
from botocore.exceptions import (
    BotoCoreError,
    ClientError,
    NoCredentialsError,
    PartialCredentialsError,
)

THROTTLE_CODES = {
    "ThrottlingException",
    "ThrottledException",
    "TooManyRequestsException",
    "ProvisionedThroughputExceededException",
    "RequestLimitExceeded",
    "LimitExceededException",
}
AUTH_CODES = {
    "ExpiredToken",
    "ExpiredTokenException",
    "InvalidClientTokenId",
    "SignatureDoesNotMatch",
    "UnrecognizedClientException",
    "AuthFailure",
    "AccessDenied",
    "AccessDeniedException",
    "InvalidIdentityToken",
}
CONNECT_TIMEOUT = 10
READ_TIMEOUT = 120

NO_RETRY = Config(
    retries={"max_attempts": 0, "mode": "standard"},
    connect_timeout=CONNECT_TIMEOUT,
    read_timeout=READ_TIMEOUT,
)


class PreflightError(Exception):
    """Credential, bucket hoac region chua san sang. Khong goi Textract."""


def utc_now_iso():
    now = datetime.now(timezone.utc)
    return now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"


def resolve_region(explicit=None):
    return explicit or os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION") or None


def make_client(service, region=None):
    session = boto3.session.Session()
    return session.client(service, region_name=resolve_region(region), config=NO_RETRY)


def is_throttle(code, http_status=None):
    return code in THROTTLE_CODES or http_status == 429


def is_auth_error(code):
    return code in AUTH_CODES


def error_fields(exc):
    """Doi exception botocore thanh (code, http_status, message)."""
    if isinstance(exc, ClientError):
        err = exc.response.get("Error") or {}
        meta = exc.response.get("ResponseMetadata") or {}
        return (
            str(err.get("Code") or "ClientError"),
            meta.get("HTTPStatusCode"),
            str(err.get("Message") or exc),
        )
    if isinstance(exc, (NoCredentialsError, PartialCredentialsError)):
        return ("NoCredentials", None, str(exc))
    if isinstance(exc, BotoCoreError):
        return (type(exc).__name__, None, str(exc))
    return (type(exc).__name__, None, str(exc))


def sts_identity(region=None):
    sts = make_client("sts", region)
    try:
        ident = sts.get_caller_identity()
    except (ClientError, BotoCoreError) as exc:
        code, _, msg = error_fields(exc)
        raise PreflightError(
            f"STS get-caller-identity loi ({code}): {msg}\n"
            "Credential Learner Lab het han hoac chua cap nhat. Mo lai lab, chep AWS Details "
            "vao ~/.aws/credentials (docs/ONBOARDING.md), roi chay lai. Khong goi Textract."
        ) from exc
    return {"account_id": ident.get("Account"), "arn": ident.get("Arn")}


def resolve_bucket(s3, account_id, explicit=None):
    candidates = []
    if explicit:
        candidates = [explicit]
    else:
        env = os.environ.get("DOCS_BUCKET") or os.environ.get("IDP_DOCS_BUCKET")
        candidates = [env] if env else [f"idp-docs-{account_id}", f"idp-docs-{account_id}-test"]
    errors = []
    for name in candidates:
        try:
            resp = s3.head_bucket(Bucket=name)
        except (ClientError, BotoCoreError) as exc:
            code, status, msg = error_fields(exc)
            errors.append(f"{name}: {code} {status or ''} {msg}".strip())
            continue
        found_region = resp.get("BucketRegion")
        if found_region and found_region != s3.meta.region_name:
            raise PreflightError(
                f"Bucket {name} o region {found_region}, client dang o {s3.meta.region_name}. "
                "Chay lai voi --region " + found_region + "."
            )
        return name
    raise PreflightError(
        "Khong tim thay bucket chua du lieu. Da thu: " + "; ".join(errors)
        + "\nTruyen --bucket <ten-bucket> hoac dat DOCS_BUCKET."
    )


def preflight(region=None, bucket=None):
    region = resolve_region(region)
    ident = sts_identity(region)
    s3 = make_client("s3", region)
    actual_region = s3.meta.region_name
    bucket_name = resolve_bucket(s3, ident["account_id"], explicit=bucket)
    textract = make_client("textract", actual_region)
    return {
        "region": actual_region,
        "account_id": ident["account_id"],
        "arn": ident["arn"],
        "bucket": bucket_name,
        "s3": s3,
        "textract": textract,
    }


def file_pages(path):
    suffix = os.path.splitext(str(path))[1].lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        return len(PdfReader(str(path)).pages)
    if suffix in (".jpg", ".jpeg", ".png"):
        return 1
    raise ValueError(f"dinh dang file khong ho tro: {path}")


def eprint(*args):
    print(*args, file=sys.stderr)
