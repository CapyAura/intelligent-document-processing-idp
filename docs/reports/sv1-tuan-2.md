Báo cáo tuần 2 (11/12 - 18/12/2026)

Đề tài: Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries (CLCO332779)
Sinh viên: Huỳnh Thuyên Nam - 24110109
Nhóm: Phạm Nguyễn Vương Quốc - 24110126
Repo: https://github.com/CapyAura/intelligent-document-processing-idp
Môi trường: AWS Academy Learner Lab, region us-east-1, dùng LabRole có sẵn

### 1. Mục tiêu tuần 2

Tuần 2 nhóm hoàn thiện chức năng chính chạy được theo hợp đồng API: SV1 làm backend Lambda cho ba route (Textract đồng bộ cho PNG/JPEG, bất đồng bộ cho PDF, parser `QUERY`/`QUERY_RESULT`, ghi kết quả và confidence vào DynamoDB, lưu raw response, xử lý các nhánh lỗi, smoke test ba tài liệu đại diện gồm mẫu nhiều trang); SV2 làm API Gateway cho ba route, nối Lambda, cấu hình CORS, giao diện theo luồng contract, phân biệt confidence thấp với query không có kết quả và ghi worklog.

### 2. Việc đã hoàn thành

| # | Công việc | Kết quả | File / commit |
|---|---|---|---|
| 1 | Chốt hợp đồng API v0.8 với SV2, cập nhật tài liệu kiến trúc, lược AI log tuần 1 | Hợp đồng v0.8 ghi bốn quyết định SV2 đã chốt, sửa đường dẫn web về `src/web/`; AI log tuần 1 lược còn 26 dòng trọng tâm | `docs/architecture/api-contract.md`, `docs/ai-log/sv1.md`; commit `11f8fe4` |
| 2 | Viết backend Lambda cho ba route theo contract | `src/backend/handler.py` (tạo tài liệu + presigned URL, analyze sync PNG/JPEG và async PDF, GET có lease 60s và hai mốc 15/30 phút, envelope lỗi, log JSON); `src/backend/query_parser.py` đọc `QUERY`/`QUERY_RESULT` cho cả dạng API và bản export console, alias lặp lấy confidence cao nhất, hòa thì lấy trang đầu; `src/backend/test_query_parser.py` 5 test trên 3 response Textract đã lưu, chạy pass 5/5; `src/backend/build.py` tạo `build/handler.zip` | `src/backend/`; commit `4d24fe8` |
| 3 | Tạo bảng `idp-documents` và Lambda `idp-api`, deploy `handler.zip` | Bảng DynamoDB `idp-documents` (PK `docId`, PAY_PER_REQUEST); Lambda `idp-api` chạy Python 3.12, handler `handler.lambda_handler`, timeout 29s, 256MB, LabRole, biến môi trường `TABLE_NAME`, `DOCS_BUCKET`, `LOW_CONFIDENCE_THRESHOLD`, `MAX_UPLOAD_BYTES`; log CloudWatch vào `/aws/lambda/idp-api` | `evidence/w2/sv1/01-lambda-idp-api.png`, `evidence/w2/sv1/02-cloudwatch-logs.png`; mô tả trong `docs/worklog/sv1-tuan-2.md` |
| 4 | Smoke test luồng chính trên Lambda thật | JPG sync trả 200 `DONE`, 9 trường (trường `number_of_leave_days` confidence 73 dưới ngưỡng 80); PDF async trả 202 `ANALYZING` rồi GET ra `DONE`, 9 trường; hợp đồng 2 trang `employment-contract-01.pdf` trả 202 rồi `DONE`, `pageCount` 2, 18 trường (13 trường có giá trị, 5 trường null do Textract không trả `QUERY_RESULT`); response thô lưu trong `raw/`. Sửa lỗi ghi DynamoDB `TypeError: Float types are not supported` bằng `_to_dynamo` chuyển float sang `Decimal` trước khi `update_item` | `src/backend/handler.py`; `evidence/w2/sv1/03-dynamodb-items.png`, `04a/b/c-dynamodb-item-multipage.png`, `05-s3-raw.png`; commit `40a2bbd` |
| 5 | Kiểm thử các nhánh lỗi trên Lambda thật | Đúng hợp đồng: 415 `UNSUPPORTED_TYPE`, 400 `BAD_REQUEST`, 400 `UPLOAD_NOT_FOUND`, 404 `NOT_FOUND`, 409 `CONFLICT`, 413 `FILE_TOO_LARGE` (PDF 6MB); rerun từ `DONE` và từ `FAILED` trả 200/202 và xóa kết quả cũ; `FAILED` `INTERRUPTED` (item `ANALYZING` thiếu `jobId` quá 15 phút), `FAILED` `TEXTRACT_FAILED` (jobId giả), `FAILED` `TEXTRACT_TIMEOUT` (PDF 30 trang, lùi `analyzeStartedAt` 1900s trên job Textract thật đang `IN_PROGRESS`) | `src/backend/handler.py`; kết quả ghi trong `docs/worklog/sv1-tuan-2.md`; commit `4d24fe8`, `64da7d5` |
| 6 | Rà và chụp lại evidence tuần 2, vẽ sơ đồ kiến trúc v1 | 7 ảnh PNG trong `evidence/w2/sv1/`, trong đó `02-cloudwatch-logs.png` chụp lại để có Account ID, Region, giờ; `docs/architecture/architecture-v1.png` kèm nguồn `.html` vẽ bằng bộ icon AWS Architecture; sửa ghi chú `architecture-v1.md`; điền prompt ngày 10/12 vào AI log tuần 1 | `evidence/w2/sv1/`, `docs/architecture/architecture-v1.html`, `docs/architecture/architecture-v1.png`; commit `40a2bbd` |
| 7 | Ghi AI log tuần 2, thêm template báo cáo tuần, ghi worklog tuần 2, điền cột "Đã sửa gì" | `docs/templates/weekly-report.md` dựng theo báo cáo tuần 1 đã nộp; `docs/worklog/sv1-tuan-2.md` 7 dòng việc, tổng 10.5 giờ; 63 ô "Đã sửa gì" trong `docs/ai-log/sv1.md` được điền | `docs/templates/weekly-report.md`, `docs/worklog/sv1-tuan-2.md`, `docs/ai-log/sv1.md`; commit `b0eebcb`, `64da7d5`, `4893b44` |
| 8 | Cập nhật hợp đồng API v0.9 và sửa đường dẫn backend trong tài liệu | Xác nhận schema DynamoDB trong contract khớp `src/backend/handler.py` (bucket lấy từ `DOCS_BUCKET`, `lowConfidenceThreshold` tính từ biến môi trường); sửa `src/lambda/` thành `src/backend/` ở `README.md` và `docs/ONBOARDING.md` | `docs/architecture/api-contract.md`, `README.md`, `docs/ONBOARDING.md`; commit `4591699` |
| 9 | Thêm header CORS cho Lambda Proxy Integration theo yêu cầu SV2 | `_json()` trong `src/backend/handler.py` trả `Access-Control-Allow-Origin` lấy từ biến môi trường `ALLOWED_ORIGIN` (mặc định `*`); không đặt `Allow-Methods`/`Allow-Headers` ở Lambda vì `OPTIONS` trả từ MOCK integration; contract lên v0.10 thêm mục CORS phía Lambda | `src/backend/handler.py`, `docs/architecture/api-contract.md`; commit `7d6eb0d` (17/12 23:32 giờ VN, 16:32 UTC) |
| 10 | SV2: Dựng frontend `src/web` và Mock API theo hợp đồng v0.8, tách cấu hình local khỏi Git | Giao diện HTML/CSS/JS chạy Mock Mode: upload, luồng sync/async, polling, hiển thị kết quả và confidence; `mock-api.js` mô phỏng ba route; `config.sample.js` làm mẫu, `config.js` được ignore | `src/web/`, commit `1ac4f67` |
| 11 | SV2: Tạo REST API Gateway `idp-sv2-api` (ID `33vhdfymn6`), ba resource, method POST/GET/OPTIONS, cấu hình CORS, deploy stage `prod` | Ba endpoint `/documents`, `/documents/{docId}`, `/documents/{docId}/analyze` lên stage `prod` (deployment `56hzwm`); kiểm tra được preflight CORS và smoke test mock | `evidence/w2/sv2/20-27`; commit `1ac4f67` |
| 12 | SV2: Deploy backend của SV1 lên Lambda `idp-api` trong account SV2, chuyển API Gateway sang Lambda Proxy Integration, OPTIONS MOCK, cấp invoke permission | Lambda `idp-api` chạy gói backend trên account SV2, bucket `idp-docs-975050051635`; API Gateway gọi Lambda thật qua invoke permission | `evidence/w2/sv2/28`; commit `db8fa4e` |
| 13 | SV2: Hoàn thiện Real API Transport trong `api-client.js`, cập nhật `app.js`/`index.html` cho Mock/Live Mode, viết test | `api-client.js` gọi API thật, inject được `fetchImpl`, vẫn tương thích Mock Mode; `test-api-client.js` và `test-ui-mode.js` chạy pass | `src/web/api-client.js`, `src/web/app.js`, `src/web/index.html`, `src/web/test-api-client.js`, `src/web/test-ui-mode.js`; commit `db8fa4e` |
| 14 | SV2: Kiểm thử Live E2E JPEG và PDF bất đồng bộ, các nhánh lỗi HTTP, CORS/preflight, responsive và browser console | JPEG sync live ra kết quả; PDF async nhận 202, poll `GET` đến `DONE`; kiểm tra đủ các mã 400/404/409/413/415/429/500 và nhánh Textract FAILED; UI responsive, console không lỗi | `evidence/w2/sv2/01-19`, `29-30`; commit `1ac4f67`, `db8fa4e` |
| 15 | SV2: Ghi worklog tuần 2 | `docs/worklog/sv2-tuan-2.md` 11 dòng việc, tổng 10.5 giờ | `docs/worklog/sv2-tuan-2.md`; commit `9b15e76` |

### 3. Bằng chứng

Ảnh chụp màn hình AWS thật, lưu ở `evidence/w2/sv1/`.

- `01-lambda-idp-api.png` - cấu hình Lambda `idp-api`: Python 3.12, handler `handler.lambda_handler`, timeout 29s, 256MB, LabRole và biến môi trường
- `02-cloudwatch-logs.png` - log group `/aws/lambda/idp-api` trên CloudWatch Logs, chụp lại toàn màn hình có Account ID, Region và giờ
- `03-dynamodb-items.png` - bảng `idp-documents` sau smoke test, 3 item đều `DONE` với `pageCount` 1/1/2
- `04a-dynamodb-item-multipage.png`, `04b-dynamodb-item-multipage.png`, `04c-dynamodb-item-multipage.png` - item của hợp đồng 2 trang trong DynamoDB: `pageCount` 2, 18 trường gồm 13 trường có giá trị và 5 trường null
- `05-s3-raw.png` - thư mục `raw/` trong bucket `idp-docs-382009256711` có các file JSON response thô của Textract

Ảnh chụp màn hình frontend và API Gateway trên account SV2, lưu ở `evidence/w2/sv2/`:

- `01-08` - giao diện ban đầu, luồng JPEG đồng bộ live, luồng PDF bất đồng bộ (202, polling), nhánh PDF FAILED
- `09-17` - các tình huống lỗi HTTP 400, 404, 409, 413, 415, 429, 500 và nhánh Textract FAILED
- `18-19` - giao diện responsive trên mobile và browser console không lỗi
- `20-27` - API Gateway `idp-sv2-api`: REST API, ba resource, method, stage `prod`, smoke test mock và CORS preflight
- `28-30` - invoke permission Lambda, frontend Live Mode khởi tạo được, luồng PDF async 202 rồi polling ra DONE

### 4. Giờ làm

| Công việc | Giờ |
|---|---|
| Chốt hợp đồng API v0.8, cập nhật tài liệu kiến trúc, gọn AI log tuần 1 (11/12) | 0.5 |
| Viết `handler.py`, `query_parser.py`, `test_query_parser.py`, `build.py` (17/12) | 3.0 |
| Tạo bảng `idp-documents`, Lambda `idp-api`, deploy `handler.zip` (17/12) | 1.0 |
| Smoke test luồng chính: JPG sync, PDF async, hợp đồng 2 trang, raw JSON (17/12) | 1.5 |
| Kiểm thử nhánh lỗi: 415, 400, 404, 409, 413, rerun, `INTERRUPTED`, `TEXTRACT_FAILED`, `TEXTRACT_TIMEOUT` (17/12) | 2.0 |
| Rà và chụp lại evidence tuần 2, vẽ `architecture-v1.png` (17/12) | 1.5 |
| Ghi AI log tuần 2, template báo cáo, rà tiến độ, worklog (17/12) | 1.0 |
| **Tổng** | **10.5** |

Bảng giờ lấy theo `docs/worklog/sv1-tuan-2.md`, các dòng ghi 17/12 làm tối 17/12. Riêng commit `7d6eb0d` (thêm CORS `_json()` theo yêu cầu SV2) có mốc 17/12 16:32 UTC, tức 23:32 tối 17/12 giờ VN, không phải sáng 18/12. Sáng 18/12 (11:44–11:48 giờ VN) chỉ có hai commit `d651f88` và `4893b44` ghi prompt và điền cột "Đã sửa gì" trong AI log; các việc này chưa cộng giờ vào worklog.

SV2 ghi 10.5 giờ trong `docs/worklog/sv2-tuan-2.md` (frontend và Mock API 1.5h, rà soát an toàn 0.5h, REST API Gateway 1.0h, CORS/preflight 0.75h, rà contract 0.5h, deploy Lambda 1.0h, Lambda Proxy và API Gateway 1.0h, Live E2E JPEG 1.0h, Real API Transport và test 1.5h, PDF async 1.0h, kiểm thử lỗi/CORS/responsive 0.75h).

### 5. Khai báo sử dụng AI

Tuần 2 SV1 dùng Claude Code (VS Code) trong hai ngày 11/12 và 17/12, tổng 34 lượt; prompt nguyên văn và phần sửa ghi trong `docs/ai-log/sv1.md` mục Tuần 2. AI soạn mã `handler.py`, `query_parser.py`, test parser, `build.py`, hướng dẫn lệnh AWS CLI và PowerShell để deploy/test, sửa lỗi Decimal, thêm CORS vào `_json()`, vẽ `architecture-v1.png`, cập nhật `api-contract.md` và các tài liệu. SV1 tự chạy mọi thao tác trên AWS Lab thật (tạo bảng, tạo Lambda, invoke ba route, PUT file lên S3, poll job, xem CloudWatch Logs, chụp ảnh evidence), tự chạy lại `python src/backend/test_query_parser.py` (5 test pass) và `python src/backend/build.py`, tự đối chiếu output từng ca lỗi với hợp đồng và tự điền cột "Đã sửa gì" trong AI log. Văn bản báo cáo này do AI soạn từ repo theo `docs/templates/weekly-report.md`; SV1 đọc lại, đối chiếu worklog, evidence và commit trước khi nộp. Tuần 2 không dùng công cụ AI nào khác.

SV2 dùng Antigravity (Gemini 4 Hydrogen) để dựng frontend và Mock API, rà soát mã nguồn và viết test, và ChatGPT (GPT 6) để hướng dẫn tạo REST API Gateway, triển khai Lambda, cấu hình CORS và kiểm thử HTTP; prompt ghi trong `docs/ai-log/sv2.md` mục Tuần 2. SV2 tự thao tác trên AWS account của mình, tự chạy `node --check`, `test-api-client.js`, `test-ui-mode.js`, tự kiểm tra HTTP/CORS và chụp evidence.

### 6. Kế hoạch tuần 3 (18/12 - 25/12)

Mục tiêu tuần 3 là dựng lại được hệ thống bằng IaC, có monitoring và tài liệu deploy/cleanup đầy đủ. SV1 (9 giờ): viết IaC CloudFormation/SAM dựng lại hệ thống (4h), đưa tag `Project` và `Owner` vào tài nguyên/template (1h), hoàn thiện README với điều kiện, deploy, cleanup và kiểm tra (2h), tự động hóa cleanup theo stack (1h), rà quyền LabRole, least privilege, encryption/secrets (1h). SV2 (9 giờ): tạo CloudWatch dashboard invocation/error/duration (2h), cấu hình alarm Errors/Duration và kiểm tra hành vi (2h), thêm log theo `docId` (1.5h), rà quyền S3/encryption/secrets/URL (2h), chụp evidence tuần 3 (1.5h).

