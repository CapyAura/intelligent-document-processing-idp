# Textract Queries cho giấy tờ hành chính

Đồ án môn Điện toán đám mây (CLCO332779), nhóm 2 người, 4 tuần.

| | |
|---|---|
| SV1 | Huỳnh Thuyên Nam - 24110109 |
| SV2 | Phạm Nguyễn Vương Quốc - 24110126 |
| Project No | P\_\_\_ |
| Region | us-east-1 |

Dùng đúng tên và MSSV trong bảng này cho thư mục nộp `P<ProjectNo>_24110109_24110126` và cho tag `Owner` của tài nguyên. Project No còn trống, chốt với giảng viên rồi điền.

## Đọc trước khi làm

| File | Nội dung |
|---|---|
| [docs/PROJECT-NOTES.md](docs/PROJECT-NOTES.md) | Đề tài, giới hạn Learner Lab, deadline, thang điểm, bẫy kỹ thuật của Textract |
| [docs/ONBOARDING.md](docs/ONBOARDING.md) | Người mới bắt đầu từ đâu, ai sở hữu file nào, luật git |
| [docs/TASKS.md](docs/TASKS.md) | Task từng tuần cho từng người, kèm điều kiện "xong" |

Tài liệu gốc của môn nằm trong `docs/reference/`.

## Cấu trúc repo dự kiến

Đây là cấu trúc đích; các thư mục/code ghi theo tuần chưa được tạo trong bản khung hiện tại. Xem [đánh giá sẵn sàng và cổng trước triển khai](docs/PROJECT-NOTES.md#72-cổng-sẵn-sàng-trước-khi-triển-khai-đầy-đủ).

```
.
├── README.md
├── docs/
│   ├── PROJECT-NOTES.md        đề tài, luật lab, deadline, thang điểm
│   ├── ONBOARDING.md           hướng dẫn cho người thứ hai
│   ├── TASKS.md                chia việc 4 tuần
│   ├── textract-notes.md       (tuần 1) ghi chú Textract Queries
│   ├── ai-log/sv1.md, sv2.md   khai báo sử dụng AI
│   ├── architecture/           (tuần 1) diagram
│   └── reference/              tài liệu môn học
├── samples/                    (tuần 1) 30 biểu mẫu mô phỏng tiếng Anh + ground-truth.csv
├── config/                     (tuần 1) query-config.json + check_query_config.py
├── src/backend/                code Textract và API
├── src/web/                    giao diện tĩnh
├── infra/                      CloudFormation template + cleanup script
└── evidence/w<N>/sv1, sv2/     ảnh chụp theo tuần, tách theo người
```

Các thư mục có ghi tuần do người phụ trách tạo lúc làm tới. Không tạo sẵn thư mục rỗng.

## Deploy

Template [infra/template.yaml](infra/template.yaml) dựng hai bucket S3, bảng DynamoDB, Lambda, REST API Gateway và log group. Template không tạo IAM mà dùng `LabRole` có sẵn của Learner Lab.

Điều kiện:

- Credential Learner Lab còn hạn (`aws sts get-caller-identity` chạy được), region `us-east-1`.
- Python 3.10+ để build zip; `bash` (Git Bash trên Windows) để chạy script cleanup.
- Account chưa có `idp-docs-<account-id>`, `idp-web-<account-id>`, bảng `idp-documents`, function `idp-api`. Nếu đã dựng tay từ trước thì xoá trước, hoặc deploy kèm `NameSuffix` (ví dụ `--parameter-overrides NameSuffix=-test`) để khỏi trùng tên.
- Tag mặc định `Project=idp-textract`, `Owner=nam`; đổi bằng `--parameter-overrides OwnerTag=<tên hoặc MSSV>`.

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)

# 1. Đóng gói Lambda (tạo build/handler.zip)
python src/backend/build.py

# 2. Bucket trung chuyển để CloudFormation upload zip (tạo một lần mỗi account)
aws s3 mb "s3://idp-artifacts-$ACCOUNT" --region us-east-1
aws s3api put-bucket-tagging --bucket "idp-artifacts-$ACCOUNT" --region us-east-1 \
  --tagging 'TagSet=[{Key=Project,Value=idp-textract},{Key=Owner,Value=nam}]'

# 3. Đóng gói template rồi deploy stack
aws cloudformation package --template-file infra/template.yaml \
  --s3-bucket "idp-artifacts-$ACCOUNT" --region us-east-1 \
  --output-template-file build/packaged.yaml
aws cloudformation deploy --template-file build/packaged.yaml \
  --stack-name idp --region us-east-1

# 4. Xem Outputs: ApiBaseUrl, WebUrl, tên bucket, bảng, function
aws cloudformation describe-stacks --stack-name idp --region us-east-1 \
  --query 'Stacks[0].Outputs' --output table
```

Upload web (bucket web là bucket duy nhất public):

```bash
cp src/web/config.sample.js src/web/config.js
# sửa src/web/config.js: apiBaseUrl = ApiBaseUrl trong Outputs, useMockApi: false,
# queryConfigPath: "config/query-config.json"
aws s3 sync src/web "s3://idp-web-$ACCOUNT" --region us-east-1 \
  --exclude "config.sample.js" --exclude "test-*" --exclude "mock-api.js"
aws s3 cp config/query-config.json "s3://idp-web-$ACCOUNT/config/query-config.json" --region us-east-1
```

`src/web/config.js` đã nằm trong `.gitignore`, không commit.

Kiểm tra:

```bash
API=$(aws cloudformation describe-stacks --stack-name idp --region us-east-1 \
  --query "Stacks[0].Outputs[?OutputKey=='ApiBaseUrl'].OutputValue" --output text)
WEB=$(aws cloudformation describe-stacks --stack-name idp --region us-east-1 \
  --query "Stacks[0].Outputs[?OutputKey=='WebUrl'].OutputValue" --output text)

# CORS preflight: phải trả 200 kèm Access-Control-Allow-Origin
curl -i -X OPTIONS "$API/documents" -H "Origin: $WEB" -H "Access-Control-Request-Method: POST"

# Tạo tài liệu: phải trả 201 kèm uploadUrl
curl -s -X POST "$API/documents" -H "Content-Type: application/json" \
  -d '{"filename":"employment-contract-03.pdf","contentType":"application/pdf","documentType":"employment-contract"}'
```

Mở `$WEB` bằng trình duyệt để chạy luồng đầy đủ. Sửa route trong template thì đổi `Description` của `ApiDeployment` (ví dụ `deploy-2`) rồi deploy lại để API Gateway tạo deployment mới.

## Cleanup

```bash
bash infra/cleanup.sh idp us-east-1
```

Script làm rỗng `idp-docs-<account-id>` (kể cả version cũ và delete marker), làm rỗng `idp-web-<account-id>`, chạy `aws cloudformation delete-stack --wait`, rồi xoá bucket `idp-artifacts-<account-id>`. Bucket artifact đặt tên khác thì truyền tham số thứ ba. Tên bucket, bảng, function và log group lấy theo Outputs của stack nên deploy kèm `NameSuffix` vẫn xoá và kiểm đúng (ví dụ `bash infra/cleanup.sh idp-test us-east-1`).

Script chỉ dọn tài nguyên do stack tạo; tài nguyên dựng tay từ tuần 2 (tên mặc định, không có `-test`) còn nguyên. Muốn dọn chúng khi credential còn hạn: trước hết tải 2 file raw `s3://idp-docs-<account-id>/raw/` về repo, rồi xoá tay bucket docs/web, bảng `idp-documents`, function `idp-api` bằng console hoặc `aws`.

Script in bảng kiểm tra cuối: stack, 3 bucket, bảng DynamoDB, Lambda, log group, REST API. Tất cả phải là "da xoa" hoặc "khong con". Kiểm thêm bằng tay nếu cần:

```bash
aws cloudformation list-stacks --region us-east-1 \
  --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE ROLLBACK_COMPLETE \
  --query "StackSummaries[?StackName=='idp']"
aws s3 ls
```

Hai bucket S3 không xoá được khi còn object, nên script làm rỗng trước rồi mới xoá stack.
