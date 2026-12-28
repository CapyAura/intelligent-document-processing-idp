Báo cáo tuần 3 (18/12 - 25/12/2026)

Đề tài: Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries (CLCO332779)
Sinh viên: Huỳnh Thuyên Nam - 24110109
Nhóm: Phạm Nguyễn Vương Quốc - 24110126
Repo: https://github.com/CapyAura/intelligent-document-processing-idp
Môi trường: AWS Academy Learner Lab, region us-east-1, dùng LabRole có sẵn

### 1. Mục tiêu tuần 3

Tuần 3 nhóm dựng lại hệ thống bằng IaC, gắn tag tài nguyên, có monitoring và tài liệu deploy/cleanup đầy đủ. SV1 viết IaC CloudFormation/SAM dựng lại hệ thống (4h), đưa tag `Project` và `Owner` vào tài nguyên/template (1h), hoàn thiện README với điều kiện, deploy, cleanup và kiểm tra (2h), tự động hóa cleanup theo stack (1h), rà quyền LabRole, least privilege, encryption/secrets (1h). SV2 tạo CloudWatch dashboard invocation/error/duration (2h), cấu hình alarm Errors/Duration và kiểm tra hành vi (2h), thêm log theo `docId` (1.5h), rà quyền S3/encryption/secrets/URL (2h), chụp evidence tuần 3 (1.5h).

### 2. Việc đã hoàn thành

| # | Công việc | Kết quả | File / commit |
|---|---|---|---|
| 1 | Viết IaC CloudFormation dựng lại hệ thống | `infra/template.yaml` dựng 2 bucket S3 (bucket docs private, Block Public Access, versioning, SSE-S3, CORS cho origin web; bucket web static website, policy chỉ `s3:GetObject`), bảng `idp-documents` (PK `docId`, PAY_PER_REQUEST, SSE), Lambda `idp-api` (Python 3.12, LabRole, timeout 29s, 256MB, biến môi trường), REST API 3 route + Lambda proxy + OPTIONS MOCK + stage `prod` + invoke permission, log group giữ 14 ngày; tham số `NameSuffix` để deploy thử không trùng tài nguyên tuần 2. Kiểm YAML bằng PyYAML: 19 resource, 6 method, tham chiếu `!Ref`/`!Sub` hợp lệ | `infra/template.yaml`; commit `17ce907` |
| 2 | Gắn tag `Project`/`Owner` vào template | Tham số `ProjectTag`/`OwnerTag` (mặc định `idp-textract`/`nam`) gắn cho 7 tài nguyên hỗ trợ tag: 2 bucket S3, bảng DynamoDB, log group, Lambda, REST API, stage `prod`. Tài nguyên con của API Gateway và `Lambda::Permission` không nhận tag trong CloudFormation, đã ghi rõ khi rà soát | `infra/template.yaml`; commit `5e22d37` |
| 3 | Deploy thử stack `idp-test` với `NameSuffix=-test` | Stack `idp-test` ở trạng thái `CREATE_COMPLETE` lúc 2026-12-24T09:23:17.800Z, có đủ Outputs `ApiBaseUrl`, `DocsBucketName`, `WebBucketName`, `WebUrl`, `TableName`, `FunctionName`. Chạy thử API trên stack vừa tạo: `POST /documents` trả 201 lúc 24/12 09:29:15 GMT (`docId` `8ce43091-...`, `status` `CREATED`, `uploadUrl` hết hạn sau 900 giây), `PUT` upload trả 200, `POST /documents/{docId}/analyze` trả 200 với `status` `DONE` lúc 09:30:26 GMT | `evidence/w3/sv1/01-stack-create-complete.png`, `03-api-create-201.png`, `04-api-analyze-done.png`; commit `7228f05` |
| 4 | Kiểm tra tag trên tài nguyên thật | Lọc theo tag `Project=idp-textract` trả về 12 tài nguyên có `Owner=nam`, gồm tài nguyên stack `idp-test` và tài nguyên tuần 2 còn lại | `evidence/w3/sv1/02-tags-all-resources.png`; commit `7228f05` |
| 5 | Viết `infra/cleanup.sh` và chạy cleanup thật theo stack | Script làm rỗng 2 bucket (xoá cả version cũ và delete marker theo từng `VersionId`), `delete-stack --wait`, xoá bucket artifact, in bảng kiểm tra tài nguyên còn lại. Đã sửa để đọc `TableName`, `FunctionName` từ Outputs của stack và suy suffix từ tên stack khi stack đã xoá, nên kiểm đúng tài nguyên `-test`. Chạy `bash infra/cleanup.sh idp-test us-east-1` xoá hết tài nguyên `-test`; kiểm tra lại thì tài nguyên tuần 2 còn nguyên: bảng `idp-documents` `ACTIVE` 4 item, Lambda `idp-api` `Active` sửa lần cuối 2026-12-17T07:26:43Z, bucket `idp-docs-382009256711` và `idp-web-382009256711` còn, raw còn 2 file | `infra/cleanup.sh`, `evidence/w3/sv1/05-cleanup-verification.png`, `06-week2-resources-intact.png`; commit `6bb25d9`, `962f7c4`, `7228f05` |
| 6 | Cập nhật README phần deploy và cleanup | Ghi điều kiện, build `handler.zip`, tạo bucket artifact, `cloudformation package`/`deploy`, upload web, lệnh kiểm tra CORS và `POST /documents`, lệnh cleanup; mục Cleanup ghi cách chạy với stack `idp-test`, script chỉ xoá tài nguyên do stack tạo, kế hoạch dọn tay tài nguyên tuần 2 sau khi tải raw | `README.md`; commit `f61b6c2`, `11ffaf2` |
| 7 | Tải 2 file raw Textract tuần 2 vào repo | Copy 2 file từ `s3://idp-docs-382009256711/raw/` vào `evidence/w2/sv1/raw/`: `7ec1508f-bb5e-47c5-a7c6-812c5cd76279.json` (120675 byte) và `85fb2b4f-b198-4ea2-883f-93debcfaae40.json` (56195 byte) | `evidence/w2/sv1/raw/`; commit `e842c23` |
| 8 | Rà soát bảo mật | `docs/security-tuan-3.md` ghi LabRole và giới hạn least privilege, bucket docs private/BPA/SSE-S3, bucket web chỉ `GetObject`, DynamoDB SSE, HTTPS qua API Gateway, không hard-code credential, không có secret ứng dụng nên không dùng Secrets Manager/Parameter Store | `docs/security-tuan-3.md`; commit `c2457d2` |
| 9 | Ghi AI log tuần 3 | Ghi prompt và phần AI tạo ra cho các ngày 18/12, 21/12, 24/12; SV1 tự điền cột "Đã sửa gì" | `docs/ai-log/sv1.md`; commit `1eedea7` |
| 10 | SV2: CloudWatch Logs theo `docId` | Ảnh CloudWatch Logs lọc theo `docId`, xác định các structured log event trong vòng đời xử lý tài liệu (tạo tài liệu, khởi chạy Textract, polling, hoàn tất); SV2 ghi 1.5 giờ ngày 21/12 | `evidence/w3/sv2/01-cloudwatch-logs-docid.jpg`; commit `a7512a8` |
| 11 | SV2: CloudWatch dashboard cho Lambda | Dashboard theo dõi Lambda Invocations, Errors, Duration; cấu hình đúng dimension `FunctionName=idp-api`, statistic và period; SV2 ghi 2.0 giờ ngày 21/12 | `evidence/w3/sv2/02-cloudwatch-dashboard.jpg`; commit `a7512a8` |
| 12 | SV2: CloudWatch Alarms cho Errors/Duration | Tạo alarm cho Lambda Errors và Duration, kiểm tra threshold, chu kỳ đánh giá; alarm ban đầu `INSUFFICIENT_DATA` do chưa có datapoint, sau request kiểm thử hợp lệ cả hai alarm chuyển sang `OK`; SV2 ghi 2.0 giờ ngày 23/12 | `evidence/w3/sv2/03-cloudwatch-alarms-created.jpg`, `11-cloudwatch-alarms-ok.jpg`; commit `0d9cba1` |
| 13 | SV2: Security Review các dịch vụ AWS | Kiểm tra S3 Block Public Access, Versioning, Encryption at Rest, CORS; rà Lambda configuration, IAM Role/policies, DynamoDB encryption, API Gateway authorization. Lưu ý: không đọc được đầy đủ một số IAM policy do `iam:GetPolicy` bị explicit deny trong Learner Lab nên SV2 ghi nhận giới hạn, không kết luận đã xác minh đầy đủ Least Privilege; SV2 ghi 2.0 giờ ngày 24/12 | `evidence/w3/sv2/04-s3-public-access.jpg` đến `10-api-gateway-authorization.jpg`, `12-iam-role-policies.jpg`, `13-s3-cors-configuration.jpg`; commit `b80c181` |
| 14 | SV2: Encryption in Transit qua HTTPS, presigned URL, SigV4 | Xác minh request PUT lên S3 dùng HTTPS và thành công; kiểm tra API Gateway HTTPS, cấu hình SigV4 và thời hạn presigned URL trong source code. `PRESIGN_EXPIRES=900` (15 phút) khác profile 5 phút trong `docs/TASKS.md`, SV2 chưa tự đổi khi chưa thống nhất nhóm; SV2 ghi 2.0 giờ ngày 24/12 | `evidence/w3/sv2/14-api-gateway-https.jpg`, `15.1-s3-presigned-url-https.jpg`, `15.2-s3-presigned-url-https.jpg`, `16-s3-sigv4-configuration.jpg`, `17-presigned-url-expiration.jpg`; commit `b80c181` |

### 3. Bằng chứng

Ảnh chụp màn hình AWS thật của SV1, lưu ở `evidence/w3/sv1/`:

- `01-stack-create-complete.png` - stack `idp-test` ở trạng thái `CREATE_COMPLETE`, có Created và đủ Outputs
- `02-tags-all-resources.png` - 12 tài nguyên có tag `Project=idp-textract`, `Owner=nam`
- `03-api-create-201.png` - `POST /documents` trên stack `idp-test` trả 201, `status` `CREATED`, có `uploadUrl`
- `04-api-analyze-done.png` - `PUT` upload trả 200, `POST /documents/{docId}/analyze` trả 200 `DONE` kèm fields
- `05-cleanup-verification.png` - kết quả `bash infra/cleanup.sh idp-test us-east-1`, tài nguyên `-test` đã xoá
- `06-week2-resources-intact.png` - bảng `idp-documents`, Lambda `idp-api`, 2 bucket tuần 2 và 2 file raw còn nguyên

Ảnh của SV2, lưu ở `evidence/w3/sv2/`:

- `01-cloudwatch-logs-docid.jpg` - CloudWatch Logs lọc theo `docId`
- `02-cloudwatch-dashboard.jpg` - dashboard Lambda (Invocations, Errors, Duration)
- `03-cloudwatch-alarms-created.jpg` - alarm Errors/Duration đã tạo
- `04-s3-public-access.jpg` - S3 Block Public Access
- `05-s3-versioning.jpg` - S3 Versioning
- `06-s3-encryption.jpg` - S3 Encryption at Rest
- `07-lambda-configuration.jpg` - Lambda configuration
- `08-lambda-permission.jpg` - quyền gọi Lambda
- `09-dynamodb-security.jpg` - DynamoDB encryption/security
- `10-api-gateway-authorization.jpg` - API Gateway authorization
- `11-cloudwatch-alarms-ok.jpg` - alarm bắn rồi trở về `OK`
- `12-iam-role-policies.jpg` - IAM Role và các policy được gắn
- `13-s3-cors-configuration.jpg` - S3 CORS configuration
- `14-api-gateway-https.jpg` - API Gateway HTTPS
- `15.1-s3-presigned-url-https.jpg`, `15.2-s3-presigned-url-https.jpg` - PUT lên S3 qua presigned URL bằng HTTPS
- `16-s3-sigv4-configuration.jpg` - cấu hình SigV4
- `17-presigned-url-expiration.jpg` - thời hạn presigned URL trong source code

### 4. Giờ làm

| Công việc | Giờ |
|---|---|
| Viết `infra/template.yaml` (21/12) | 4.0 |
| Thêm tag `Project`/`Owner` vào template (21/12) | 1.0 |
| Viết `infra/cleanup.sh` (21/12) | 1.0 |
| Điền mục Deploy/Cleanup vào README (21/12) | 2.0 |
| Ghi chú rà soát bảo mật (21/12) | 1.0 |
| Ghi AI log, worklog tuần 3, pull rebase với commit của SV2 (21/12) | 0.5 |
| Tải 2 file raw Textract tuần 2 từ S3 về repo (24/12) | 0.5 |
| Deploy stack `idp-test` với `NameSuffix=-test`, kiểm tra Outputs (24/12) | 1.0 |
| Chạy thử API trên stack `idp-test` (24/12) | 0.5 |
| Chạy cleanup `idp-test`, kiểm tra tài nguyên tuần 2 còn nguyên (24/12) | 0.5 |
| Chụp và đối chiếu 6 ảnh evidence tuần 3 (24/12) | 0.5 |
| **Tổng** | **12.5** |

Bảng giờ SV1 lấy theo `docs/worklog/sv1-tuan-3.md`.

SV2, lấy theo `docs/worklog/sv2-tuan-3.md`:

| Công việc | Giờ |
|---|---|
| Kiểm tra CloudWatch Logs, lọc theo `docId` (21/12) | 1.5 |
| Thiết lập CloudWatch Dashboard cho Lambda (21/12) | 2.0 |
| Tạo CloudWatch Alarms Errors/Duration và kiểm tra trạng thái (23/12) | 2.0 |
| Security Review các dịch vụ AWS (24/12) | 2.0 |
| Kiểm tra Encryption in Transit HTTPS, presigned URL, SigV4 (24/12) | 2.0 |
| **Tổng** | **9.5** |

### 5. Khai báo sử dụng AI

Tuần 3 SV1 dùng Claude Code (VS Code) từ 18/12 đến 24/12; prompt nguyên văn và phần AI tạo ra ghi trong `docs/ai-log/sv1.md` mục Tuần 3. AI soạn `infra/template.yaml`, `infra/cleanup.sh`, các đoạn Deploy/Cleanup trong `README.md`, ghi chú `docs/security-tuan-3.md`, hướng dẫn lệnh AWS CLI để deploy/kiểm tra/cleanup, nhận xét ảnh evidence và soạn báo cáo này. SV1 tự chạy deploy stack `idp-test`, chạy thử API, chạy cleanup, tải 2 file raw, chụp ảnh evidence, đối chiếu output với yêu cầu và tự điền cột "Đã sửa gì" trong AI log. Văn bản báo cáo này do AI soạn từ repo theo `docs/templates/weekly-report.md`; SV1 đọc lại, đối chiếu worklog, evidence và commit trước khi nộp.

SV2 khai ChatGPT (GPT 6) trong `docs/ai-log/sv2.md` cho các việc CloudWatch Logs, Dashboard, Alarm, Security Review và evidence tuần 3; danh sách prompt tuần 3 đã có nhưng bảng tuần 3 trong `docs/ai-log/sv2.md` còn để trống các cột ngày, phần AI tạo ra, đã sửa và commit, chờ SV2 điền.

### 6. Kế hoạch tuần 4 (25/12 - 01/01)

Trước hạn tuần 3 (15:00 ngày 25/12): SV2 đã bổ sung `docs/worklog/sv2-tuan-3.md` và evidence rà soát bảo mật (commit `b80c181`), còn thiếu điền bảng tuần 3 trong `docs/ai-log/sv2.md`; SV1 đã cập nhật worklog ngày 24/12, đã điền cột "Đã sửa gì" trong AI log, còn thiếu cột Commit trong AI log và commit báo cáo.

Tuần 4 SV1 (10 giờ): rà ground truth ≥30 mẫu, chốt research question và protocol trước khi đo (2h); đo Queries theo ground truth: coverage/độ đúng/confidence, latency và tải thử nhỏ (1.5h); chạy AnalyzeDocument FORMS trên cùng dữ liệu để so sánh (1.5h); hoàn thiện báo cáo kết quả, phương pháp, biểu đồ và phần triển khai/kiểm thử (4h); viết lỗi gặp và bài học dựa trên worklog thật (1h). SV2 (10 giờ): Cost Explorer tổng hợp theo service/tag và khoảng thời gian (1.5h); tính chi phí mỗi tài liệu và nêu phương án tối ưu (1.5h); viết phần bảo mật và chi phí của báo cáo (2.5h); dọn dẹp tài nguyên sau phiên/cuối dự án và lưu bằng chứng (1.5h); viết kịch bản và quay demo hệ thống live ≤10 phút, cả hai tham gia (3h).
