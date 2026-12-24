Báo cáo tuần 3 (18/12 - 25/12/2026)

Đề tài: Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries (CLCO332779)
Sinh viên: Huỳnh Thuyên Nam - 24110109
Nhóm: Phạm Nguyễn Vương Quốc - 24110126
Repo: https://github.com/CapyAura/intelligent-document-processing-idp
Môi trường: AWS Academy Learner Lab, region us-east-1, dùng LabRole có sẵn

> Bản tạm: phần của SV2 còn chờ `docs/worklog/sv2-tuan-3.md`, bảng AI log tuần 3 trong `docs/ai-log/sv2.md` và evidence rà soát bảo mật. Cập nhật trước hạn nộp 15:00 ngày 25/12/2026.

### 1. Mục tiêu tuần 3

Tuần 3 nhóm dựng lại hệ thống bằng IaC, gắn tag tài nguyên, có monitoring và tài liệu deploy/cleanup đầy đủ. SV1 viết IaC CloudFormation/SAM dựng lại hệ thống (4h), đưa tag `Project` và `Owner` vào tài nguyên/template (1h), hoàn thiện README với điều kiện, deploy, cleanup và kiểm tra (2h), tự động hóa cleanup theo stack (1h), rà quyền LabRole, least privilege, encryption/secrets (1h). SV2 tạo CloudWatch dashboard invocation/error/duration (2h), cấu hình alarm Errors/Duration và kiểm tra hành vi (2h), thêm log theo `docId` (1.5h), rà quyền S3/encryption/secrets/URL (2h), chụp evidence tuần 3 (1.5h).

### 2. Việc đã hoàn thành

| # | Công việc | Kết quả | File / commit |
|---|---|---|---|
| 1 | Viết IaC CloudFormation dựng lại hệ thống | `infra/template.yaml` dựng 2 bucket S3 (bucket docs private, Block Public Access, versioning, SSE-S3, CORS cho origin web; bucket web static website, policy chỉ `s3:GetObject`), bảng `idp-documents` (PK `docId`, PAY_PER_REQUEST, SSE), Lambda `idp-api` (Python 3.12, LabRole, timeout 29s, 256MB, biến môi trường), REST API 3 route + Lambda proxy + OPTIONS MOCK + stage `prod` + invoke permission, log group giữ 14 ngày; tham số `NameSuffix` để deploy thử không trùng tài nguyên tuần 2. Kiểm YAML bằng PyYAML: 19 resource, 6 method, tham chiếu `!Ref`/`!Sub` hợp lệ | `infra/template.yaml`; commit `17ce907` |
| 2 | Gắn tag `Project`/`Owner` vào template | Tham số `ProjectTag`/`OwnerTag` (mặc định `idp-textract`/`nam`) gắn cho 7 tài nguyên hỗ trợ tag: 2 bucket S3, bảng DynamoDB, log group, Lambda, REST API, stage `prod`. Tài nguyên con của API Gateway và `Lambda::Permission` không nhận tag trong CloudFormation, đã ghi rõ khi rà soát | `infra/template.yaml`; commit `5e22d37` |
| 3 | Deploy thử stack `idp-test` với `NameSuffix=-test` | Stack `idp-test` ở trạng thái `CREATE_COMPLETE` lúc 2026-12-24T09:23:17.800Z, có đủ Outputs `ApiBaseUrl`, `DocsBucketName`, `WebBucketName`, `WebUrl`, `TableName`, `FunctionName`. Chạy thử API trên stack vừa tạo: `POST /documents` trả 201 lúc 24/12 09:29:15 GMT (`docId` `8ce43091-...`, `status` `CREATED`, `uploadUrl` hết hạn sau 900 giây), `PUT` upload trả 200, `POST /documents/{docId}/analyze` trả 200 với `status` `DONE` lúc 09:30:26 GMT | `evidence/w3/sv1/01-stack-create-complete.png`, `03-api-create-201.png`, `04-api-analyze-done.png`; commit `1cddb59` |
| 4 | Kiểm tra tag trên tài nguyên thật | Lọc theo tag `Project=idp-textract` trả về 12 tài nguyên có `Owner=nam`, gồm tài nguyên stack `idp-test` và tài nguyên tuần 2 còn lại | `evidence/w3/sv1/02-tags-all-resources.png`; commit `1cddb59` |
| 5 | Viết `infra/cleanup.sh` và chạy cleanup thật theo stack | Script làm rỗng 2 bucket (xoá cả version cũ và delete marker theo từng `VersionId`), `delete-stack --wait`, xoá bucket artifact, in bảng kiểm tra tài nguyên còn lại. Đã sửa để đọc `TableName`, `FunctionName` từ Outputs của stack và suy suffix từ tên stack khi stack đã xoá, nên kiểm đúng tài nguyên `-test`. Chạy `bash infra/cleanup.sh idp-test us-east-1` xoá hết tài nguyên `-test`; kiểm tra lại thì tài nguyên tuần 2 còn nguyên: bảng `idp-documents` `ACTIVE` 4 item, Lambda `idp-api` `Active` sửa lần cuối 2026-12-17T07:26:43Z, bucket `idp-docs-382009256711` và `idp-web-382009256711` còn, raw còn 2 file | `infra/cleanup.sh`, `evidence/w3/sv1/05-cleanup-verification.png`, `06-week2-resources-intact.png`; commit `6bb25d9`, `cceb85a`, `1cddb59` |
| 6 | Cập nhật README phần deploy và cleanup | Ghi điều kiện, build `handler.zip`, tạo bucket artifact, `cloudformation package`/`deploy`, upload web, lệnh kiểm tra CORS và `POST /documents`, lệnh cleanup; mục Cleanup ghi cách chạy với stack `idp-test`, script chỉ xoá tài nguyên do stack tạo, kế hoạch dọn tay tài nguyên tuần 2 sau khi tải raw | `README.md`; commit `f61b6c2`, `68434b8` |
| 7 | Tải 2 file raw Textract tuần 2 vào repo | Copy 2 file từ `s3://idp-docs-382009256711/raw/` vào `evidence/w2/sv1/raw/`: `7ec1508f-bb5e-47c5-a7c6-812c5cd76279.json` (120675 byte) và `85fb2b4f-b198-4ea2-883f-93debcfaae40.json` (56195 byte) | `evidence/w2/sv1/raw/`; commit `21a8b95` |
| 8 | Rà soát bảo mật | `docs/security-tuan-3.md` ghi LabRole và giới hạn least privilege, bucket docs private/BPA/SSE-S3, bucket web chỉ `GetObject`, DynamoDB SSE, HTTPS qua API Gateway, không hard-code credential, không có secret ứng dụng nên không dùng Secrets Manager/Parameter Store | `docs/security-tuan-3.md`; commit `c2457d2` |
| 9 | Ghi AI log tuần 3 | Ghi prompt và phần AI tạo ra cho các ngày 18/12, 21/12, 24/12; cột "Đã sửa gì" để SV1 tự điền | `docs/ai-log/sv1.md`; commit `2a05bba` |
| 10 | SV2: CloudWatch dashboard và alarm cho Lambda | Ảnh dashboard giám sát Lambda (Invocations, Errors, Duration), ảnh alarm Errors/Duration đã tạo và ảnh alarm bắn rồi trở về `OK`. Chờ SV2 xác nhận trong worklog tuần 3 | `evidence/w3/sv2/02-cloudwatch-dashboard.jpg`, `03-cloudwatch-alarms-created.jpg`, `11-cloudwatch-alarms-ok.jpg`; commit `a7512a8`, `0d9cba1` |
| 11 | SV2: Log theo `docId` | Ảnh CloudWatch Logs lọc theo `docId`. Chờ SV2 xác nhận trong worklog tuần 3 | `evidence/w3/sv2/01-cloudwatch-logs-docid.jpg`; commit `a7512a8` |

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
- `11-cloudwatch-alarms-ok.jpg` - alarm bắn rồi trở về `OK`

### 4. Giờ làm

| Công việc | Giờ |
|---|---|
| Viết `infra/template.yaml` (21/12) | 4.0 |
| Thêm tag `Project`/`Owner` vào template (21/12) | 1.0 |
| Viết `infra/cleanup.sh` (21/12) | 1.0 |
| Điền mục Deploy/Cleanup vào README (21/12) | 2.0 |
| Ghi chú rà soát bảo mật (21/12) | 1.0 |
| Ghi AI log, worklog tuần 3, pull rebase với commit của SV2 (21/12) | 0.5 |
| **Tổng** | **9.5** |

Bảng giờ lấy theo `docs/worklog/sv1-tuan-3.md` hiện tại. Buổi 24/12 (deploy `idp-test`, chạy thử API, cleanup, tải raw, chụp evidence) chưa được cộng vào worklog, cần cập nhật ngày và giờ thực tế trước khi nộp. SV2 chưa có `docs/worklog/sv2-tuan-3.md` nên bảng giờ của SV2 chưa có.

### 5. Khai báo sử dụng AI

Tuần 3 SV1 dùng Claude Code (VS Code) từ 18/12 đến 24/12; prompt nguyên văn và phần AI tạo ra ghi trong `docs/ai-log/sv1.md` mục Tuần 3. AI soạn `infra/template.yaml`, `infra/cleanup.sh`, các đoạn Deploy/Cleanup trong `README.md`, ghi chú `docs/security-tuan-3.md`, hướng dẫn lệnh AWS CLI để deploy/kiểm tra/cleanup, nhận xét ảnh evidence và soạn báo cáo này. SV1 tự chạy deploy stack `idp-test`, chạy thử API, chạy cleanup, tải 2 file raw, chụp ảnh evidence, đối chiếu output với yêu cầu và tự điền cột "Đã sửa gì" trong AI log. Văn bản báo cáo này do AI soạn từ repo theo `docs/templates/weekly-report.md`; SV1 đọc lại, đối chiếu worklog, evidence và commit trước khi nộp.

SV2 khai ChatGPT (GPT 6) trong `docs/ai-log/sv2.md` cho các việc CloudWatch Logs, Dashboard, Alarm, Security Review và evidence tuần 3, nhưng bảng AI log tuần 3 chưa điền đủ cột; chờ SV2 hoàn thiện.

### 6. Kế hoạch tuần 4 (25/12 - 01/01)

Trước hạn tuần 3 (15:00 ngày 25/12), SV2 bổ sung `docs/worklog/sv2-tuan-3.md`, bảng AI log tuần 3 và evidence rà soát bảo mật; SV1 cập nhật worklog ngày 24/12 và commit báo cáo.

Tuần 4 SV1 (10 giờ): rà ground truth ≥30 mẫu, chốt research question và protocol trước khi đo (2h); đo Queries theo ground truth: coverage/độ đúng/confidence, latency và tải thử nhỏ (1.5h); chạy AnalyzeDocument FORMS trên cùng dữ liệu để so sánh (1.5h); hoàn thiện báo cáo kết quả, phương pháp, biểu đồ và phần triển khai/kiểm thử (4h); viết lỗi gặp và bài học dựa trên worklog thật (1h). SV2 (10 giờ): Cost Explorer tổng hợp theo service/tag và khoảng thời gian (1.5h); tính chi phí mỗi tài liệu và nêu phương án tối ưu (1.5h); viết phần bảo mật và chi phí của báo cáo (2.5h); dọn dẹp tài nguyên sau phiên/cuối dự án và lưu bằng chứng (1.5h); viết kịch bản và quay demo hệ thống live ≤10 phút, cả hai tham gia (3h).
