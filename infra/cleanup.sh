#!/usr/bin/env bash
# Xoa stack CloudFormation va cac bucket khong nam trong stack (bucket artifact).
# Dung: bash infra/cleanup.sh [stack-name] [region] [artifact-bucket]
set -euo pipefail

STACK="${1:-idp}"
REGION="${2:-us-east-1}"

ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
ARTIFACT_BUCKET="${3:-idp-artifacts-$ACCOUNT}"

stack_output() {
  aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text 2>/dev/null || true
}

DOCS_BUCKET=$(stack_output DocsBucketName)
WEB_BUCKET=$(stack_output WebBucketName)
TABLE=$(stack_output TableName)
FUNC=$(stack_output FunctionName)
# Stack khong con (chay lai script) thi suy suffix tu ten stack idp-test -> -test.
SUFFIX=""
if [ "${STACK#idp}" != "$STACK" ]; then SUFFIX="${STACK#idp}"; fi
if [ -z "$DOCS_BUCKET" ] || [ "$DOCS_BUCKET" = "None" ]; then DOCS_BUCKET="idp-docs-$ACCOUNT$SUFFIX"; fi
if [ -z "$WEB_BUCKET" ] || [ "$WEB_BUCKET" = "None" ]; then WEB_BUCKET="idp-web-$ACCOUNT$SUFFIX"; fi
if [ -z "$TABLE" ] || [ "$TABLE" = "None" ]; then TABLE="idp-documents$SUFFIX"; fi
if [ -z "$FUNC" ] || [ "$FUNC" = "None" ]; then FUNC="idp-api$SUFFIX"; fi

empty_bucket() {
  local bucket="$1" kind objs
  if ! aws s3api head-bucket --bucket "$bucket" --region "$REGION" >/dev/null 2>&1; then
    echo "bo qua bucket $bucket (khong ton tai)"
    return
  fi
  aws s3 rm "s3://$bucket" --recursive --only-show-errors >/dev/null 2>&1 || true
  # Bucket bat versioning con object cu va delete marker, phai xoa theo tung VersionId.
  for kind in Versions DeleteMarkers; do
    while :; do
      objs=$(aws s3api list-object-versions --bucket "$bucket" --region "$REGION" \
        --query "${kind}[].{Key:Key,VersionId:VersionId}" --output json)
      if [ "$objs" = "[]" ] || [ "$objs" = "null" ] || [ -z "$objs" ]; then break; fi
      aws s3api delete-objects --bucket "$bucket" --region "$REGION" \
        --delete "{\"Objects\": $objs, \"Quiet\": true}" >/dev/null
    done
  done
  echo "da lam rong bucket $bucket"
}

empty_bucket "$DOCS_BUCKET"
empty_bucket "$WEB_BUCKET"

if aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" >/dev/null 2>&1; then
  aws cloudformation delete-stack --stack-name "$STACK" --region "$REGION"
  echo "dang xoa stack $STACK..."
  aws cloudformation wait stack-delete-complete --stack-name "$STACK" --region "$REGION"
  echo "da xoa stack $STACK"
else
  echo "stack $STACK khong ton tai, bo qua"
fi

empty_bucket "$ARTIFACT_BUCKET"
if aws s3api head-bucket --bucket "$ARTIFACT_BUCKET" --region "$REGION" >/dev/null 2>&1; then
  aws s3api delete-bucket --bucket "$ARTIFACT_BUCKET" --region "$REGION"
  echo "da xoa bucket artifact $ARTIFACT_BUCKET"
fi

echo "== Kiem tra con lai =="
aws cloudformation describe-stacks --stack-name "$STACK" --region "$REGION" \
  --query 'Stacks[0].StackStatus' --output text 2>/dev/null || echo "stack $STACK: da xoa"
for b in "$DOCS_BUCKET" "$WEB_BUCKET" "$ARTIFACT_BUCKET"; do
  if aws s3api head-bucket --bucket "$b" --region "$REGION" >/dev/null 2>&1; then
    echo "bucket $b: CON"
  else
    echo "bucket $b: da xoa"
  fi
done
# Tên RestApi trùng tên function (idp-api + NameSuffix), nên dùng $FUNC cho cả prefix log.
for check in \
  "dynamodb describe-table --table-name $TABLE" \
  "lambda get-function --function-name $FUNC" \
  "logs describe-log-groups --log-group-name-prefix /aws/lambda/$FUNC" \
  "apigateway get-rest-apis --query items[?name=='$FUNC']"; do
  # shellcheck disable=SC2086
  out=$(aws $check --region "$REGION" --output text 2>/dev/null || true)
  if [ -z "$out" ] || echo "$out" | grep -qi "None"; then
    echo "$check: khong con"
  else
    echo "$check: CON -> $out"
  fi
done
