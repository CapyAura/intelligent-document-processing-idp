# Báo cáo cuối kỳ: Hệ thống trích xuất thông tin giấy tờ hành chính bằng Amazon Textract Queries

| Mục | Giá trị |
|---|---|
| Môn học | CLCO332779 Điện toán đám mây |
| Sinh viên 1 | Huỳnh Thuyên Nam, 24110109 |
| Sinh viên 2 | Phạm Nguyễn Vương Quốc, 24110126 |
| Repo | https://github.com/CapyAura/intelligent-document-processing-idp |
| Region | us-east-1 |
| Ngày | 31/12/2026 |
| Project No | P___ (chưa điền) |
| Trạng thái | Bản thảo báo cáo cuối kỳ, phạm vi Phase 1 |

## 1. Giới thiệu

Nhóm làm một hệ thống web nhận giấy tờ hành chính dạng scan hoặc ảnh, hỏi Amazon Textract Queries theo danh sách trường cố định của từng loại giấy tờ, rồi trả về giá trị từng trường kèm `Confidence` do Textract tính. Hệ thống chạy trên AWS Academy Learner Lab, region `us-east-1`, dùng các dịch vụ Textract, S3, Lambda, DynamoDB và API Gateway theo yêu cầu [B2].

### 1.1 Mục tiêu

- Trích xuất trường cho 9 loại giấy tờ tiếng Anh: service-contract, employment-contract, lease-agreement, sale-contract, leave-application, staff-id-replacement, student-confirmation, payment-request, transfer-request. Mỗi loại có bộ query riêng trong `config/query-config.json`.
- Trả về từng trường một cặp `value` và `confidence` trong thang 0 đến 100. Trường không tìm thấy có `value: null` và `confidence: null`; giao diện đánh dấu trường có confidence dưới ngưỡng 80.
- Nhận file PNG, JPEG và PDF. Ảnh đi `AnalyzeDocument` đồng bộ, PDF đi `StartDocumentAnalysis` bất đồng bộ. Tài liệu và response thô lưu ở S3, trạng thái và trường đã trích xuất lưu ở DynamoDB.
- Trả lời câu hỏi nghiên cứu [B3]: trên cùng 30 mẫu và cùng ground truth, Textract Queries so với `AnalyzeDocument` FORMS ra sao về coverage, độ đúng, confidence và latency. Phương pháp, số đo và biểu đồ nằm ở các phần sau của báo cáo.

### 1.2 Phạm vi Phase 1

Nhóm đã làm những phần sau:

- Web tĩnh 3 bước upload, theo dõi xử lý và xem kết quả; backend một Lambda function phục vụ 3 route; bảng DynamoDB `idp-documents`; template CloudFormation tạo S3, DynamoDB, Lambda, API Gateway; script cleanup.
- Tag `Project=idp-textract`, `Owner=nam` trên tài nguyên; log group `/aws/lambda/idp-api` giữ 14 ngày. Dashboard và alarm CloudWatch được tạo trên console, ghi ở phần kiểm thử và giám sát.
- Bộ 30 mẫu tổng hợp tiếng Anh, 21 PDF và 9 JPG, kèm ground truth. Textract Queries chỉ hỗ trợ tiếng Anh; FORMS hỗ trợ thêm Spanish, Italian, Portuguese, French và German. Tiếng Việt không nằm trong nhóm ngôn ngữ của cả hai tính năng, nên bộ mẫu tiếng Việt không phải phép thử hợp lệ.
- Benchmark Queries và FORMS trên AWS cho cùng 30 mẫu, chấm offline từ response thô.

Bản nộp còn gồm ảnh console và response thô trong `evidence/w1` đến `evidence/w4`, worklog có giờ theo từng tuần, AI log của hai thành viên và báo cáo tuần. Lúc viết báo cáo, nhóm chưa quay video demo; [B5] yêu cầu buổi demo dài tối đa 10 phút, và mục kịch bản demo còn chờ trong worklog tuần 4.

Những phần sau thuộc hướng phát triển, chưa làm trong Phase 1:

- Phase 2: tự phân loại giấy tờ [B3]. Hiện người dùng chọn loại giấy tờ trên giao diện, và loại đã chọn quyết định bộ query gửi lên Textract.
- Phase 3: luồng duyệt khi confidence thấp [B3]. Hiện hệ thống chỉ đánh dấu trường dưới ngưỡng; trường trống và trường confidence thấp đã tách thành hai trạng thái riêng để làm đầu vào cho Phase 3.
- Đăng nhập và phân quyền cho API; file TIFF; hợp đồng API còn hai route tùy chọn `GET /documents/{docId}/raw` và `GET /documents` mà template không dựng.
- Dọn dẹp tài nguyên sau buổi demo. Các bước đã chạy và phần còn lại ghi ở mục 3.6.

### 1.3 Dữ liệu mẫu và ground truth

`samples/make_samples.py` sinh 30 tài liệu tổng hợp tiếng Anh gồm 21 PDF và 9 JPG, trải trên 9 loại giấy tờ, mỗi loại 3 hoặc 4 file. `samples/ground-truth.csv` ghi giá trị chuẩn của từng trường. `benchmark/align_ground_truth.py` đối chiếu số lượng và thứ tự alias giữa ground truth và `config/query-config.json`, xuất `benchmark/gt-aligned.csv` và `benchmark/alias-mapping.md`.

`benchmark/gt-aligned.csv` có 320 dòng trên toàn bộ 30 file. 319 dòng chấm được điểm; 1 dòng của `lease-agreement-01.pdf`, field `lessee_address`, bị loại vì không chấm được. Có 50 field, tương ứng 72 alias và 96 query trong config. Trong 319 slot chấm được, 166 slot so sánh theo `casefold` và 153 slot theo `exact_case`, mỗi chế độ 25 field. Dòng bị loại cũng thuộc `casefold`, nên tính trên cả 320 dòng thì là 167 và 153.

| Loại giấy tờ | File | Query | Slot chấm được |
|---|---:|---:|---:|
| lease-agreement | 4 | 14 | 55 |
| employment-contract | 3 | 18 | 54 |
| service-contract | 4 | 11 | 44 |
| sale-contract | 3 | 14 | 42 |
| staff-id-replacement | 4 | 7 | 28 |
| leave-application | 3 | 9 | 27 |
| payment-request | 3 | 8 | 24 |
| transfer-request | 3 | 8 | 24 |
| student-confirmation | 3 | 7 | 21 |
| Tổng | 30 | 96 | 319 |

Rà trên 319 slot chấm được phát hiện 31 nhóm (file, field) trùng tên, gồm 62 slot, nằm ở 10 file thuộc 3 loại service-contract, sale-contract và lease-agreement. Trong 31 nhóm, đúng một nhóm trùng giá trị hoàn toàn: `service-contract-02.pdf`, field `company_name`. 30 nhóm còn lại có giá trị khác nhau; không nhóm nào chỉ khác hoa thường hoặc khoảng trắng. Nhóm trùng sinh ra từ các alias khác nhau cùng ánh xạ về một field, ví dụ `party_a_address` và `party_b_address` cùng là field `address`. Tính cả dòng bị loại của `lease-agreement-01.pdf` thì có 32 nhóm, 64 slot ở 11 file. Loại service-contract gồm 4 file trong `gt-aligned.csv`: `service-contract-01.pdf` đến `03.pdf` và `service-agreement-01.pdf`. Bộ FORMS dùng chung ground truth qua `benchmark/forms-key-map.csv`, ánh xạ 50 nhãn key thô sang 50 field theo tỷ lệ 1:1.

Mỗi slot chấm được ứng với một cặp (file, alias) kèm `occurrence_index`; các alias trùng field được chấm riêng từng slot. `gt-aligned.csv` là đầu vào chung cho cả hai lần đo, nên Queries và FORMS so trên cùng tập 319 slot. Phương pháp chấm, cách xử lý alias trùng và các số đo chi tiết trình bày ở phần kết quả benchmark.

## 2. Kiến trúc hệ thống

### 2.1 Sơ đồ kiến trúc

![Sơ đồ kiến trúc](../architecture/architecture-v1.png)

Bản nộp là `architecture-v1.png`, dựng từ `architecture-v1.html` với icon lấy từ bộ AWS Architecture Icons chính thức. Ảnh xuất bằng trình duyệt nên không phải ảnh chụp console và không chứa Account ID. Môi trường làm việc không mở được draw.io; bản Mermaid trong `docs/architecture/architecture-v1.md` giữ lại làm bản nháp đối chiếu. Sơ đồ gồm 2 bucket S3, API Gateway REST, Lambda API dùng `LabRole`, DynamoDB và hai nhánh Textract (đồng bộ cho ảnh, bất đồng bộ cho PDF), khớp với các tài nguyên mà `infra/template.yaml` tạo.

### 2.2 Thành phần và lý do chọn

| Thành phần | Vai trò | Lý do chọn | Ràng buộc Lab |
|---|---|---|---|
| Amazon Textract Queries | Hỏi thẳng từng trường và nhận `Confidence` từng trường | Đề bài yêu cầu [B1] | Chỉ hỗ trợ tiếng Anh nên bộ mẫu dùng tiếng Anh |
| S3 bucket tài liệu | Chứa file gốc, response thô và file benchmark | Rẻ, không cần EC2; thay cho ổ đĩa của server | Bucket private, bật Block Public Access |
| S3 bucket web | Chạy web tĩnh 3 bước | Rẻ và không cần máy chủ | Chỉ bucket này public đọc |
| Lambda (1 function) | Xử lý cả 3 route: tạo tài liệu, khởi tạo job, hỏi lại job trong lượt `GET` | Không phải quản máy chủ, không cần thêm Lambda poller | Phải dùng `LabRole` có sẵn; concurrency tối đa 10 |
| DynamoDB | Lưu trạng thái tài liệu và trường đã trích xuất | UI đọc nhanh theo `docId` | Item tối đa 400 KB nên response thô để ở S3 |
| API Gateway REST | Cổng HTTPS duy nhất cho web, bật CORS | Một endpoint cho cả 3 route | Không có hạn mức riêng ngoài quota chung của Lab |
| Polling `GetDocumentAnalysis` | Lấy kết quả job bất đồng bộ | Không cần thêm quyền nào ngoài quyền gọi Textract | Trust policy của `LabRole` thiếu `textract.amazonaws.com`; trần Get là 50 TPS ở `us-east-1` |

### 2.3 Luồng xử lý một tài liệu

1. Người dùng chọn file và loại giấy tờ trên web. Web gọi `POST /documents` với `filename`, `contentType`, `documentType`.
2. Lambda kiểm `contentType` thuộc PNG, JPEG, PDF và `documentType` thuộc 9 loại trong config; sai thì trả 415 hoặc 400. Lambda sinh `docId` dạng UUID v4, ghi item `CREATED` vào DynamoDB với `s3Key = uploads/{docId}.{ext}`, rồi trả 201 kèm presigned URL cho lệnh PUT, hạn 900 giây, kèm header `Content-Type` và `maxUploadBytes` 5242880.
3. Trình duyệt PUT file trực tiếp vào bucket tài liệu theo presigned URL. File không đi qua API Gateway hay Lambda.
4. Web gọi `POST /documents/{docId}/analyze`. Lambda gọi `HeadObject` kiểm file đã lên; thiếu file trả 400 `UPLOAD_NOT_FOUND`, file quá 5 MiB trả 413, sai loại trả 415. Lệnh `UpdateItem` có điều kiện đặt trạng thái `ANALYZING`, `analyzeStartedAt`, `etag` và xoá `jobId`, `lockUntil`, `fields`, `pageCount`, `error`; item đang `ANALYZING` thì trả 409 `CONFLICT`.
5. Nhánh đồng bộ cho PNG và JPEG: Lambda gọi `AnalyzeDocument` với `FeatureTypes = ["QUERIES"]` trong chính lời gọi đó, ghi `fields`, `pageCount`, trạng thái `DONE` rồi trả 200. Textract lỗi thì ghi `FAILED` với mã `TEXTRACT_FAILED` và trả 500.
6. Nhánh bất đồng bộ cho PDF: Lambda gọi `StartDocumentAnalysis` không kèm `NotificationChannel`, ghi `jobId` và `ANALYZING` trước khi trả 202.
7. Web poll `GET /documents/{docId}` mỗi 2 đến 3 giây, mặc định 2500 ms. Khi item đang `ANALYZING`, Lambda xin lease `lockUntil` 60 giây trên DynamoDB rồi gọi `GetDocumentAnalysis` đúng một lần. Job `IN_PROGRESS` thì giữ nguyên trạng thái; `SUCCEEDED` thì lấy hết block qua `NextToken`, ghi response thô vào `raw/{docId}.json` trên bucket tài liệu, ghi `fields` và `pageCount` vào DynamoDB rồi chuyển `DONE`; `FAILED` của Textract ghi `TEXTRACT_FAILED`.
8. Giao diện chỉ đọc bản xem trong DynamoDB: `fields` theo alias, `lowConfidenceThreshold` và `error` nếu có. UI không cần biết tài liệu đi nhánh đồng bộ hay bất đồng bộ.

Hai mốc thời gian đếm từ `analyzeStartedAt`: item `ANALYZING` thiếu cả `fields` lẫn `jobId` quá 15 phút bị ghi `FAILED` với mã `INTERRUPTED`, và job còn `IN_PROGRESS` quá 30 phút bị ghi `FAILED` với mã `TEXTRACT_TIMEOUT`. Lease 60 giây ngăn hai lượt `GET` đồng thời cùng gọi `GetDocumentAnalysis`.

### 2.4 Quyết định về VPC

Đoạn ghi trong `docs/architecture/architecture-v1.md` về VPC, chép nguyên văn:

> Đề cho VPC như một ví dụ về phần nền. Kiến trúc này serverless hoàn toàn, không có thành phần nào chạy trong subnet, nên nhóm dùng VPC mặc định của account và không tạo thêm; nếu đưa Lambda vào VPC thì phải thêm NAT Gateway, vừa tốn credit vừa tăng điểm hỏng mà không đổi lại được gì về bảo mật.

Kế hoạch tuần 1 [B4] ghi "set up the foundation (VPC/IAM LabRole/S3...)". Ngoặc đơn đó liệt kê ví dụ về phần nền, không phải danh sách bắt buộc: cùng câu đó nhắc IAM `LabRole`, mà Lab cấm tạo role. Nhóm ghi nhận VPC mặc định `vpc-0cd799900ef814a6f` với 6 subnet trải từ `us-east-1a` đến `us-east-1f`, ảnh `evidence/w1/sv1/02-vpc-default.png`, và không dựng VPC thứ hai.

`infra/template.yaml` không có tài nguyên EC2, RDS, subnet, NAT Gateway hay endpoint nào. Lambda chạy ngoài VPC và gọi S3, DynamoDB, Textract qua endpoint công khai. Đưa Lambda vào VPC sẽ phải thêm NAT Gateway để ra Internet, tốn credit và thêm một chỗ có thể hỏng lúc demo. Gateway endpoint cho S3 và DynamoDB miễn phí nhưng chỉ dùng được khi Lambda nằm trong VPC; Textract không có gateway endpoint, phải dùng interface endpoint tính tiền theo giờ, mỗi AZ một endpoint. Rubric [G51] chấm sơ đồ phải khớp hệ thống đã deploy, nên nhóm không vẽ VPC rỗng.

Nếu giảng viên yêu cầu phải có VPC riêng, cách không cần dựng EC2 là tạo VPC với subnet riêng, đưa Lambda vào, thêm gateway endpoint cho S3 và DynamoDB, thêm interface endpoint cho Textract và không dùng NAT. Cách này phát sinh chi phí theo giờ nên cần xoá endpoint ngay sau buổi chạy và hỏi trước khi làm.

### 2.5 Polling thay cho SNS/SQS

`StartDocumentAnalysis` nhận thông báo hoàn tất qua `NotificationChannel`, và tham số đó đòi một `RoleArn` mà `textract.amazonaws.com` được phép assume. Ngày 11/12/2026 nhóm kiểm tra trust policy của `LabRole` trên account `382009256711`, region `us-east-1`: policy liệt kê 52 service principal ở dòng 9 đến 60, không có `textract.amazonaws.com`. Có `sns.amazonaws.com` ở dòng 13 và `sqs.amazonaws.com` ở dòng 31, nhưng bên cần được tin trong luồng này là Textract. Lab cấm tạo IAM role, nên nhóm bỏ đường SNS/SQS và chốt phương án polling:

- Lambda gọi `StartDocumentAnalysis` không kèm `NotificationChannel`, ghi `jobId` và `ANALYZING` vào DynamoDB trước khi trả 202.
- Không có Lambda poller riêng. Lượt `GET /documents/{docId}` khi thấy `ANALYZING` tự gọi `GetDocumentAnalysis` một lần, sau khi giữ được lease `lockUntil` trên DynamoDB.
- Hai mốc 15 phút cho lượt analyze bị ngắt và 30 phút cho job quá hạn, đếm từ `analyzeStartedAt`.
- Luồng không có lời gọi `lambda:InvokeFunction` nào, nên nhóm không phải xác minh quyền này trong từng account.

Trần `GetDocumentAnalysis` là 50 TPS ở `us-east-1`; 30 tài liệu chạy tuần tự không chạm ngưỡng. Bằng chứng là ba ảnh `01b`, `01c`, `01d` trong `evidence/w1/sv1/`, nối dòng 1 đến 66 của trust policy. Hệ quả của quyết định này được kể lại trong phần lỗi gặp và bài học.

### 2.6 Hợp đồng API

Hợp đồng ở trạng thái nháp v0.10 trong `docs/architecture/api-contract.md`. Body và response dùng JSON UTF-8, thời gian theo ISO 8601 UTC, `docId` là UUID v4, API không có đăng nhập. Lỗi trả về theo một envelope chung gồm `code` và `message`.

| Method | Đường dẫn | Trạng thái trả về | Việc làm |
|---|---|---|---|
| POST | `/documents` | 201 | Tạo item `CREATED`, trả presigned URL cho PUT |
| POST | `/documents/{docId}/analyze` | 200 nhánh đồng bộ, 202 nhánh bất đồng bộ | Kiểm file, khởi tạo phân tích |
| GET | `/documents/{docId}` | 200 cho mọi trạng thái, kể cả `FAILED` | Đọc trạng thái, gọi Textract khi cần |
| OPTIONS | cả 3 route | 200 | Preflight CORS, tích hợp MOCK |

Stage là `/prod`. Mã lỗi gồm 400 `BAD_REQUEST` và `UPLOAD_NOT_FOUND`, 404 `NOT_FOUND`, 409 `CONFLICT`, 413 `FILE_TOO_LARGE`, 415 `UNSUPPORTED_TYPE`, 429 `THROTTLED`, 500 `INTERNAL` và `TEXTRACT_FAILED`. Trạng thái tài liệu đi `CREATED`, `ANALYZING`, rồi `DONE` hoặc `FAILED`; không có trạng thái `UPLOADED` riêng vì file tồn tại được kiểm ở bước analyze. Mã `FAILED` gồm `TEXTRACT_FAILED`, `TEXTRACT_TIMEOUT` và `INTERRUPTED`. Chạy lại analyze trên item `DONE` hoặc `FAILED` sẽ ghi đè kết quả cũ.

Response của `GET` gồm `fields` theo alias trong config của loại giấy tờ đó, `lowConfidenceThreshold` lấy từ biến môi trường của Lambda, và `error`. Trường không tìm thấy có `value: null, confidence: null`; trường tìm thấy nhưng Textract trả confidence 0 có `confidence: 0`. Ngưỡng do server trả về để giao diện không tự đặt. Các tham số còn lại: tối đa 15 query mỗi trang cho nhánh đồng bộ và 30 query mỗi trang cho nhánh bất đồng bộ, `PRESIGN_EXPIRES` 900 giây, `MAX_UPLOAD_BYTES` 5242880.

`GET /documents/{docId}` với `docId` không có trong bảng trả 404 `NOT_FOUND`. Method hoặc đường dẫn ngoài 3 route trả 404 `NOT_FOUND` với câu "Không tìm thấy đường dẫn". Body JSON không đọc được trả 400 `BAD_REQUEST`. Ảnh JPEG và PNG chỉ nhận qua `AnalyzeDocument` nên mode của chúng là `sync`; PDF luôn có mode `async`.

CORS đặt ở ba nơi. API Gateway có 3 method `OPTIONS` kiểu MOCK trả 200 với `Access-Control-Allow-Origin` bằng origin của bucket web, `Access-Control-Allow-Headers: Content-Type` và `Access-Control-Allow-Methods` theo route. Lambda tự thêm `Access-Control-Allow-Origin` vào mọi response kể cả response lỗi, lấy từ biến `ALLOWED_ORIGIN`; template đặt biến này bằng origin của bucket web, giá trị mặc định trong code là `*` cho account chưa cố định origin và API không dùng cookie. Bucket tài liệu có CORS rule cho origin `http://idp-web-<account-id>.s3-website-us-east-1.amazonaws.com`, method PUT và GET, header `content-type`, max age 600 giây; origin static website dùng `http`. Presigned URL được ký kèm `Content-Type`, nên client gửi sai header sẽ nhận 403 `SignatureDoesNotMatch`.

Một điểm lệch giữa các văn bản: `PRESIGN_EXPIRES` đang là 900 giây trong khi ghi chú profile của nhóm ghi 5 phút. Người rà soát không tự đổi để tránh làm hỏng luồng upload đang chạy; giá trị này cần nhóm chốt lại trước khi nộp, và nếu đổi phải thử lại upload từ trình duyệt.

## 3. Triển khai

### 3.1 Cấu trúc mã nguồn

| Đường dẫn | Nội dung |
|---|---|
| `infra/template.yaml` | CloudFormation 326 dòng, tạo 19 tài nguyên |
| `infra/cleanup.sh` | Script xoá stack và các bucket, 90 dòng |
| `src/backend/handler.py` | Lambda API, 3 route, 589 dòng |
| `src/backend/query_parser.py` | Tách `QUERY`/`QUERY_RESULT`, 97 dòng |
| `src/backend/build.py` | Đóng gói `build/handler.zip`, 29 dòng |
| `src/backend/test_query_parser.py` | 5 test method cho parser, 108 dòng |
| `config/query-config.json` | 9 loại giấy tờ, 96 query, 153 dòng |
| `config/check_query_config.py` | Soát config với ground truth, 100 dòng |
| `src/web/` | `index.html`, `style.css`, `app.js`, `api-client.js`, `mock-api.js`, `config.sample.js`, hai script test Node |
| `samples/` | 30 tài liệu, `ground-truth.csv`, `make_samples.py` |
| `benchmark/` | Protocol, script align, script đo và chấm Queries/FORMS, CSV kết quả |
| `docs/` | Kiến trúc, benchmark, worklog, báo cáo tuần, AI log, tài liệu tham chiếu |
| `evidence/w1` đến `evidence/w4` | Ảnh console và response thô theo từng tuần |

### 3.2 Hạ tầng CloudFormation

Template dài 326 dòng, khai báo `AWSTemplateFormatVersion` 2010-09-09 và tạo 19 tài nguyên. Template không tạo tài nguyên `AWS::IAM::*` nào; Lambda dùng `arn:aws:iam::<account-id>:role/LabRole` có sẵn. Ba tham số: `NameSuffix` mặc định rỗng để đặt tên khác khi account đã có tài nguyên trùng tên, `ProjectTag` mặc định `idp-textract`, `OwnerTag` mặc định `nam`.

19 tài nguyên chia ra: 2 bucket, 1 bucket policy, 1 bảng DynamoDB, 1 log group, 1 Lambda function, 1 REST API, 3 resource đường dẫn, 3 method AWS_PROXY, 3 method OPTIONS, 1 deployment, 1 stage và 1 quyền cho API Gateway gọi function.

Các tài nguyên chính:

- `DocsBucket` và `WebBucket`, tên `idp-docs-${AWS::AccountId}${NameSuffix}` và `idp-web-${AWS::AccountId}${NameSuffix}`. Bucket tài liệu bật versioning, bốn mục Block Public Access, SSE-S3 `AES256`, CORS cho origin của bucket web. Bucket web cấu hình static website hosting với `index.html`, hai mục Block Public Access liên quan bucket policy để `false`, SSE-S3. `WebBucketPolicy` chỉ cấp `s3:GetObject` cho `Principal: *` trên `${WebBucket}/*`.
- `DocumentsTable`, tên `idp-documents${NameSuffix}`, khoá chính `docId` kiểu S, chế độ `PAY_PER_REQUEST`, bật `SSESpecification.SSEEnabled`.
- `ApiFunction`, tên `idp-api${NameSuffix}`, runtime `python3.12`, handler `handler.lambda_handler`, 256 MB, timeout 29 giây, role `LabRole`, code lấy từ `../build/handler.zip`. Biến môi trường gồm `TABLE_NAME`, `DOCS_BUCKET`, `ALLOWED_ORIGIN`, `MAX_UPLOAD_BYTES` 5242880 và `LOW_CONFIDENCE_THRESHOLD` 80.
- `ApiLogGroup` `/aws/lambda/idp-api${NameSuffix}` giữ log 14 ngày.
- `RestApi` tên `idp-api${NameSuffix}` kiểu REGIONAL cùng các resource `/documents`, `/documents/{docId}`, `/documents/{docId}/analyze`, 3 method tích hợp AWS_PROXY và 3 method OPTIONS kiểu MOCK. `ApiDeployment` phụ thuộc cả 6 method, stage `prod`. `ApiInvokePermission` cho `apigateway.amazonaws.com` gọi function.
- Sáu output: `ApiBaseUrl`, `DocsBucketName`, `WebBucketName`, `WebUrl`, `TableName`, `FunctionName`.

Bảy tài nguyên mang tag `Project` và `Owner` khai báo trong template: hai bucket, bảng, log group, function, REST API và stage. Stack được deploy thử với tên `idp-test` ngày 24/12/2026 và đi được hết một vòng POST 201, PUT 200, analyze 200 ra `DONE`. Ảnh bằng chứng ở `evidence/w3/sv1/`: `01-stack-create-complete.png`, `02-tags-all-resources.png`, `03-api-create-201.png`, `04-api-analyze-done.png`. Stack test đã được xoá, kiểm tra còn lại ở `05-cleanup-verification.png`; tài nguyên dựng tay từ tuần 2 vẫn giữ, ảnh `06-week2-resources-intact.png`. Template không có alarm hay dashboard CloudWatch; hai thứ đó được tạo trên console, ghi ở phần kiểm thử và giám sát.

### 3.3 Backend Lambda

`handler.py` chỉ dùng boto3 có sẵn trong runtime và thư viện chuẩn. Một hàm `lambda_handler` gọi `_dispatch`, hàm này chọn việc theo method và đường dẫn bằng biểu thức chính quy, nên cả 3 route nằm trong một function và không cần cấu hình resource riêng cho từng route trong code. Lỗi được gom vào một exception `AppError` mang status, code, message; `ClientError` của AWS được đổi thành 429 `THROTTLED` nếu mã nằm trong danh sách throttle (`ThrottlingException`, `Throttling`, `ProvisionedThroughputExceededException`, `RequestLimitExceeded`, `TooManyRequestsException`, `SlowDown`) hoặc HTTP 429, còn lại thành 500 `INTERNAL`. 429 do Lambda chạm concurrency 10 sinh ra ở API Gateway trước khi vào handler nên không đi qua envelope này.

Các hàm chính chia theo việc: `_create_document`, `_analyze_document`, `_poll_job`, `_get_document`, `_public_view`, `_set_failed`. `_public_view` chỉ trả về `docId`, `documentType`, `mode`, `status`, `createdAt`, `updatedAt`, `pageCount`, `lowConfidenceThreshold`, `fields` khi `DONE` và `error`. Các trường nội bộ `jobId`, `lockUntil`, `analyzeStartedAt`, `etag`, `s3Key`, `filename` không ra khỏi Lambda.

Ghi trạng thái đều dùng `UpdateItem` có `ConditionExpression`, nên hai request đồng thời không ghi đè nhau. `_analyze_document` chỉ nhận item ở `CREATED`, `DONE` hoặc `FAILED`; item đang `ANALYZING` trả 409 và không bị mở lượt mới. `_set_failed` khi được gọi từ nhánh async chỉ ghi nếu `analyzeStartedAt` và `jobId` còn đúng lượt vừa đọc, để một lượt cũ về muộn không xoá kết quả của lượt mới.

Một item trong `idp-documents` gồm `docId` làm khoá chính, `filename`, `documentType`, `contentType`, `mode`, `status`, `createdAt`, `updatedAt`, `s3Key`, `pageCount`, `fields`, `error`, cùng các trường nội bộ `jobId`, `lockUntil`, `analyzeStartedAt`, `etag`. Tên bảng và tên bucket lấy từ biến môi trường, không lưu trong item. Ngưỡng confidence cũng vậy: mỗi lần đọc, `_public_view` gắn `lowConfidenceThreshold` lấy từ biến môi trường, nên đổi ngưỡng chỉ cần đổi cấu hình Lambda. `_get_item` đọc với `ConsistentRead=True` để lượt `GET` ngay sau `analyze` thấy trạng thái vừa ghi. Nhánh analyze đồng bộ gửi `QueriesConfig` dựng từ `_queries_for(doc_type)` của config; response Textract được đưa qua `parse_queries` để ra dict `{alias: {value, confidence}}`. Ảnh chỉ đi đường đồng bộ, PDF chỉ đi đường bất đồng bộ, khác benchmark tuần 4 nơi PDF một trang vẫn chạy `AnalyzeDocument`.

`query_parser.py` nhận hai định dạng block: API thật có `Relationships` nối `QUERY` với `QUERY_RESULT` và `QUERY_RESULT` với các `WORD`, còn bản export từ console không có `Relationships` thì ghép theo thứ tự trong cùng trang. Câu trả lời rỗng bị coi là không tìm thấy và để `null/null`; confidence 0 vẫn được giữ vì Textract có trả về. Alias chuẩn hoá bằng cách gộp khoảng trắng và viết hoa. Nếu cùng một alias xuất hiện ở nhiều trang, parser chọn confidence cao nhất; bằng nhau thì chọn trang nhỏ hơn. `test_query_parser.py` có 5 test method, trong đó một method chạy qua 3 response `leave-application` đã lưu từ tuần 1 và so với file CSV của console.

### 3.4 Cấu hình truy vấn Textract Queries

`config/query-config.json` dài 153 dòng, đặt `version` 1, `language` "en", `feature_types` `["QUERIES"]`, và `limits` với `max_queries_per_page_sync` 15, `max_queries_per_page_async` 30. Phần `document_types` có 9 loại; mỗi loại gồm danh sách pattern file trong `samples/` và danh sách query, mỗi query gồm `alias`, `field`, `text`. Toàn config có 96 query, 72 alias và 50 field. Mỗi alias là khoá trong kết quả trả về, còn field là tên trường trong ground truth mà alias đó trỏ tới; nhiều alias có thể cùng trỏ một field.

Số query theo loại: employment-contract 18, lease-agreement 14, sale-contract 14, service-contract 11, leave-application 9, payment-request 8, transfer-request 8, staff-id-replacement 7, student-confirmation 7. Mức cao nhất là 18 query, dưới trần 30 của nhánh async; các loại có file ảnh phải dùng trần 15 của nhánh sync.

`config/check_query_config.py` soát config với `samples/ground-truth.csv` và thoát mã 1 nếu có lỗi. Nó kiểm mỗi loại khớp ít nhất một file trong ground truth, không file nào thuộc hai loại, alias không trùng trong một loại, số query không vượt trần theo mode (nhóm toàn PDF dùng trần 30, nhóm có ảnh dùng trần 15), và tập field của config trùng tập field của CSV. Lần chạy đạt in thông báo "OK: query config phu du field, alias duy nhat, khong vuot han muc."

`src/backend/build.py` tạo zip phẳng gồm `handler.py`, `query_parser.py` và một bản `query-config.json` đặt cạnh chúng, không gồm test. Lambda đọc config lúc cold start vào `_QUERY_CONFIG`, lấy `_DOC_TYPES` và `_MAX_QUERIES_SYNC` từ đó.

### 3.5 Giao diện web

Frontend là HTML, CSS và JavaScript thuần, không cần bước build. `index.html` chia trang thành ba khu vực: Upload Document, Processing Workflow và Extraction Results, kèm bộ chọn Mock API Scenario cho lúc chạy thử. `config.sample.js` được commit với `apiBaseUrl` là placeholder, `useMockApi: true`, `pollIntervalMs` 2500 và `queryConfigPath` trỏ tới `config/query-config.json`. Người chạy copy file này thành `src/web/config.js` rồi sửa URL thật; `config.js` nằm trong `.gitignore` để mỗi account giữ URL riêng.

`api-client.js` tách phần gọi mạng khỏi giao diện, dùng chung một interface cho Mock API và `fetch()`. `mock-api.js` mô phỏng `POST /documents`, `PUT` upload, `POST /documents/{docId}/analyze`, `GET /documents/{docId}`, trạng thái `FAILED` và các envelope lỗi của hợp đồng, để thử UI khi không gọi AWS. `app.js` kiểm loại giấy tờ và kích thước file; giới hạn kích thước lấy từ `maxUploadBytes` do server trả, không hard-code 5 MB. Danh sách loại giấy tờ và câu hỏi hiển thị cạnh từng field lấy từ `query-config.json`. Ô kết quả phân biệt trường đúng ngưỡng, trường confidence thấp kể cả 0%, trường `null` không tìm thấy và trạng thái lỗi. Khi analyze trả 202, `app.js` poll mỗi 2 đến 3 giây cho tới `DONE` hoặc `FAILED`.

Hai script test chạy bằng Node: `test-api-client.js` kiểm lớp transport, và `test-ui-mode.js` kiểm mọi `document.getElementById` trong `app.js` đều có id trong `index.html`, cùng các tình huống lỗi khi cập nhật giao diện. Cả hai chạy offline bằng `node` mà không cần trình duyệt; muốn thử bằng tay thì chạy `python -m http.server 8000` từ gốc repo rồi mở `http://localhost:8000/src/web/` với cờ `useMockApi`.

### 3.6 Quy trình deploy và cleanup

`README.md` ghi các bước deploy và các kiểm tra sau deploy. Các lệnh chính:

```bash
python src/backend/build.py
aws s3 mb s3://idp-artifacts-$ACCOUNT
aws cloudformation package --template-file infra/template.yaml \
  --s3-bucket idp-artifacts-$ACCOUNT --output-template-file build/packaged.yaml
aws cloudformation deploy --template-file build/packaged.yaml --stack-name idp
aws cloudformation describe-stacks --stack-name idp
aws s3 sync src/web s3://idp-web-$ACCOUNT --exclude config.sample.js \
  --exclude "test-*" --exclude mock-api.js
aws s3 cp config/query-config.json s3://idp-web-$ACCOUNT/config/query-config.json
```

Điều kiện trước khi deploy: credential còn hạn, region `us-east-1`, Python 3.10 trở lên và `bash` (Git Bash trên Windows) cho script cleanup. Account không được có sẵn các tên `idp-docs-<account-id>`, `idp-web-<account-id>`, `idp-documents`, `idp-api`; nếu trùng thì deploy với `NameSuffix`, ví dụ `-test`. Sau deploy, kiểm CORS bằng `OPTIONS` và tạo tài liệu bằng `POST /documents`, mong đợi 201 kèm `uploadUrl`. Khi thêm route phải đổi `ApiDeployment` Description (ví dụ `deploy-2`), nếu không CloudFormation giữ deployment cũ. Các bước kiểm chứng thao tác tay trên console được ghi trong `README.md`.

`infra/cleanup.sh` nhận tên stack, region và tên bucket artifact. Script đọc output của stack để biết tên bucket, bảng, function; nếu stack đã xoá thì suy tên theo hậu tố, ví dụ `idp-test` cho ra `-test`. Nó làm rỗng bucket tài liệu theo từng `VersionId` cả bản cũ lẫn delete marker (bucket có versioning), làm rỗng bucket web, chạy `delete-stack --wait`, rồi rỗng và xoá bucket artifact. Cuối cùng script in bảng kiểm stack, 3 bucket, bảng, Lambda, log group, REST API phải hiện "da xoa" hoặc "khong con". Stack test đã chạy hết script và được kiểm lại (ảnh `evidence/w3/sv1/05-cleanup-verification.png`).

Script chỉ xử lý tài nguyên thuộc stack. Các tài nguyên dựng tay từ tuần 2 còn trong account: bảng `idp-documents`, Lambda `idp-api`, hai bucket `idp-docs-382009256711` và `idp-web-382009256711`, cùng 2 file response thô dưới `s3://idp-docs-382009256711/raw/`. Các tài nguyên này phải tải dữ liệu ra trước khi xoá tay, và việc cleanup sau demo chưa được thực hiện tại thời điểm viết báo cáo. Worklog tuần 4 của SV2 ghi mục này ở trạng thái chờ sau demo.

## 4. Bảo mật

Phần này dựa trên template, code trong repo và kết quả rà soát của hai thành viên trong `docs/security-tuan-3.md` và `docs/reports/sv2-tuan-4.md`.

IAM. Template không tạo IAM user, group, role hay access key nào. Lambda dùng `LabRole` có sẵn, nên quyền của function rộng hơn mức tối thiểu theo từng dịch vụ và nhóm chưa đạt least privilege theo tiêu chí [G54]. Người rà soát gặp explicit deny với `iam:GetPolicy` nên chưa xác minh đủ nội dung policy; báo cáo không kết luận IAM đạt least privilege. Muốn siết lại thì phải tạo role riêng chỉ có `s3:*` trên hai bucket, `dynamodb:*` trên bảng `idp-documents`, `textract:AnalyzeDocument`, `startDocumentAnalysis`, `getDocumentAnalysis`, và quyền ghi log trên log group của function; Lab cấm tạo role nên nhóm không làm được trong môi trường này.

Xác thực API. Cả 3 route để `AuthorizationType: NONE`, không có Cognito, IAM authorization hay Lambda authorizer, nên ai có URL đều gọi được. Đây là giới hạn của bản demo môn học, không phải cấu hình dùng cho production. `docId` là UUID v4 khó đoán nên không liệt kê được tài liệu của người khác nếu không biết `docId`, nhưng người gọi API vẫn tạo được tài liệu mới và gọi analyze tốn credit. API Gateway tự sinh 429 khi Lambda chạm concurrency 10, và response đó có thể không theo envelope lỗi của nhóm.

Dữ liệu lưu trữ. Bucket tài liệu private, bật đủ bốn mục Block Public Access, bật versioning, mã hoá SSE-S3 `AES256`, không có bucket policy public. CORS chỉ mở cho origin của bucket web, method PUT và GET, header `content-type`, max age 600 giây. Bucket web public có chủ đích để chạy website tĩnh; policy chỉ cho `s3:GetObject` trên `arn:aws:s3:::idp-web-<account-id>/*`, không cấp `ListBucket`, `PutObject` hay `DeleteObject`. DynamoDB bật mã hoá at rest (`SSESpecification.SSEEnabled`), chế độ `PAY_PER_REQUEST`, không truy cập public; chỉ Lambda đọc ghi qua `LabRole`. RBAC của DynamoDB chưa rà ở mức bảng con.

Đường truyền. API Gateway chỉ có endpoint HTTPS `https://<api-id>.execute-api.us-east-1.amazonaws.com/prod`. Presigned URL cũng dùng HTTPS và hết hạn sau 900 giây; bucket tài liệu không mở public để khỏi phải ký URL dài hạn. Thời hạn 900 giây lệch với ghi chú 5 phút trong profile, như đã nêu ở mục 2.6.

Secrets. Ứng dụng không có mật khẩu database hay API key bên thứ ba: Textract, S3 và DynamoDB đều gọi bằng quyền của `LabRole`. Biến môi trường của Lambda chỉ chứa tên bảng, tên bucket, origin, ngưỡng và giới hạn kích thước, không phải thông tin bí mật, nên nhóm không dùng Secrets Manager hay Parameter Store. Code và template không chứa credential; credential của Learner Lab chỉ nằm trong `~/.aws/credentials` trên máy chạy lệnh. `.gitignore` chặn `.aws/`, `.env`, `*.pem`, `*.ppk` và `src/web/config.js`. File `config.js` chỉ chứa API base URL và cờ mock, không chứa khoá.

Ghi log. Log group `/aws/lambda/idp-api` giữ log 14 ngày. Mỗi dòng là một object JSON có `level`, `step`, `ts`, `docId`, và các trường phụ như `status`, `code`, `documentType`, `mode`, `key`; nội dung trích xuất từ tài liệu không được ghi vào log. Thông báo lỗi Textract ghi trong `error.message` ở DynamoDB chỉ là câu chung như "Textract không đọc được tài liệu".

`.gitignore` ghi quy ước: ảnh evidence có Account ID giữ ngoài repo và nộp kèm zip. Trong repo vẫn có thư mục `evidence/` lưu ảnh console và response thô theo từng tuần cho hai thành viên đối chiếu.

Rà soát tuần 3 để lại vài việc chưa xác minh được: chạy `validate-template` trước khi deploy, kiểm lại bucket tài liệu vẫn private sau khi template tạo, và đối chiếu origin CORS trong response thật với origin của bucket web. Các tài nguyên dựng tay từ tuần 2 chưa nằm trong template, nên cấu hình bảo mật của chúng phải rà lại bằng tay trước khi xoá, đúng danh sách ở mục 3.6.

## 5. Phương pháp benchmark Queries so với FORMS

### 5.1 Câu hỏi nghiên cứu

Benchmark đặt hai câu hỏi. Thứ nhất, trên 30 mẫu tài liệu tiếng Anh tổng hợp gồm 9 loại giấy tờ, Amazon Textract Queries và FORMS (cùng là feature của `AnalyzeDocument`) cho kết quả trích xuất trường thông tin khác nhau thế nào về coverage, độ đúng, confidence và latency. Thứ hai, confidence của Queries có đủ tin cậy để dùng làm cảnh báo khi câu trả lời sai không.

Hai feature chạy trên cùng bộ 30 file, cùng ground truth và cùng cách chấm; đầu vào Textract khác nhau ở `FeatureTypes` và ở cấu hình đi kèm. Queries nhận 96 câu hỏi, 72 alias, trả lời theo từng alias. FORMS không nhận câu hỏi, trả về các cặp KEY/VALUE dạng `Relationships` rồi được map về cùng 50 field. Mỗi đơn vị chấm là một slot `(file, alias)`, phân biệt bằng `occurrence_index` khi một file có nhiều giá trị của cùng field.

| Hạng mục | Số lượng |
|---|---|
| File mẫu | 30 file, 21 PDF và 9 JPG, 9 loại giấy tờ, 3 đến 4 file mỗi loại |
| Câu hỏi Queries | 96 query, 72 alias, 50 field |
| Slot cấu hình | 320 |
| Slot chấm được | 319, sau khi loại 1 slot |
| Slot `casefold` | 166 slot, 25 field |
| Slot `exact_case` | 153 slot, 25 field |
| Nhãn KEY của FORMS | 50 nhãn map 1:1 sang 50 field trong `benchmark/forms-key-map.csv` |

Nguồn: `config/query-config.json`, `benchmark/gt-aligned.csv`, `benchmark/forms-key-map.csv`, `docs/benchmark/protocol.md`.

### 5.2 Ground truth và cách chấm điểm

`benchmark/align_ground_truth.py` đối chiếu ground truth trong `samples/` với `config/query-config.json` và xuất `benchmark/gt-aligned.csv` gồm 320 dòng. Trong đó 319 dòng có `scorable = yes`; 1 dòng bị loại là `lease-agreement-01.pdf` / `lessee_address`, lần xuất hiện thứ hai. File `gt-aligned.csv` ghi lý do: mẫu chỉ có một dòng địa chỉ của lessor, không có dòng địa chỉ lessee nên không có đáp án chuẩn cho `lessee_address`. Slot bị loại này vẫn có thuộc tính `casefold` trong `gt-aligned.csv`.

Ba chỉ số chính trên 319 slot chấm được:

- Accuracy = số slot đúng / 319.
- Coverage = số slot đã trả lời / 319.
- Đúng/đã trả lời = số slot đúng / số slot đã trả lời.

Mỗi slot được xếp vào một trong ba nhãn. Đúng là câu trả lời sau chuẩn hoá khớp ground truth. Sai là có câu trả lời nhưng khác ground truth. Trống là không có câu trả lời: với Queries là null, chuỗi rỗng, chỉ có khoảng trắng hoặc không có `QUERY_RESULT`; với FORMS là không có cặp KEY/VALUE nào map được vào field, hoặc giá trị rỗng sau chuẩn hoá. Không chấm điểm từng phần: câu trả lời thiếu một phần từ so với ground truth vẫn tính là sai.

Chuẩn hoá dùng chung cho hai feature: Unicode NFKC, trim, gộp khoảng trắng liên tiếp. Trường `exact_case` giữ nguyên hoa thường; trường `casefold` hạ chữ trước khi so. Với FORMS, key còn được bỏ dấu `:` ở cuối và hạ chữ để tra bảng 50 nhãn; value giữ nguyên dấu `:` và chỉ qua NFKC, trim, gộp khoảng trắng. Tỷ lệ phần trăm trong báo cáo làm tròn 1 chữ số thập phân. Ngưỡng cảnh báo lấy từ biến `LOW_CONFIDENCE_THRESHOLD` của backend, giá trị mặc định 80 (`src/backend/handler.py:30`, `docs/architecture/api-contract.md:224`).

Kết quả align cũng cho thấy 31 nhóm `(file, field)` trùng tên gồm 62 slot, nằm ở 10 file thuộc 3 loại tài liệu; trong đó có 1 nhóm trùng giá trị hoàn toàn (`service-contract-02.pdf`, field `company_name`). Các slot trùng được chấm riêng theo `occurrence_index`.

### 5.3 Quy trình đo và kiểm soát

Benchmark gọi trực tiếp AWS SDK bằng credential Learner Lab của tài khoản 382009256711, region `us-east-1`, không đi qua API Gateway hay Lambda của hệ thống. Queries đo ngày 30/12/2026; FORMS đo ngày 31/12/2026; cùng 30 file, cùng máy chạy, cùng region. Mỗi file được gọi đúng một lần, không retry.

| Feature | Ngày đo | Đường gọi | Số file | Số slot | Số lần gọi Textract |
|---|---|---|---|---|---|
| Queries | 30/12/2026 | sync 1 trang | 20 (11 PDF 1 trang, 9 JPG) | 168 | 86 |
| Queries | 30/12/2026 | async nhiều trang | 10 PDF | 151 | gồm trong 86 |
| FORMS | 31/12/2026 | sync 1 trang | 20 (11 PDF 1 trang, 9 JPG) | 168 | 70 |
| FORMS | 31/12/2026 | async nhiều trang | 10 PDF | 151 | gồm trong 70 |

Queries sync gọi `AnalyzeDocument` với `FeatureTypes = ["QUERIES"]`; async gọi `StartDocumentAnalysis` rồi `GetDocumentAnalysis` mỗi giây, gửi `Pages: ["*"]` cho từng query. FORMS sync và async gửi `FeatureTypes = ["FORMS"]` và không gửi `QueriesConfig`. Trong 30 file, 20 file sync gồm 11 PDF 1 trang và 9 JPG; 10 file còn lại đều là PDF nhiều trang và gọi async.

Benchmark gửi `Pages: ["*"]` khi async, còn backend hiện tại chỉ gửi `Text` và `Alias` trong `_queries_for` (`src/backend/handler.py:174`). Benchmark cũng gọi sync cho PDF 1 trang, trong khi `MODE_BY_TYPE` của backend xếp mọi PDF vào đường async (`src/backend/handler.py:38`). Hai khác biệt này nằm ở cách đo, không nằm ở kết quả chấm; khi đọc latency và coverage cần đối chiếu với backend thật.

Thời gian đo bằng `time.perf_counter`. Với async, khoảng cách giữa hai lần poll là 1 giây, có nhiễu; số lần poll và thời gian chờ được ghi trong `queries-timing.csv` và `forms-timing.csv`. Raw JSON của từng file được lưu ở `evidence/w4/sv1/raw/queries/` và `evidence/w4/sv1/raw/forms/` (mỗi thư mục 30 file), đồng thời đẩy lên `s3://idp-docs-382009256711/benchmark/raw/queries/` (2.523.004 byte) và `s3://idp-docs-382009256711/benchmark/raw/forms/` (2.834.446 byte). Điểm được chấm offline từ raw bằng `python -X utf8 benchmark/score.py --feature queries` và `python -X utf8 benchmark/score.py --feature forms`; lần chấm lại gần nhất từ raw ghi trong báo cáo là 30/12/2026 12:08:11 UTC cho Queries và 31/12/2026 07:13:25 UTC cho FORMS.

Các biện pháp kiểm soát khác:

- Input đã đẩy sẵn lên S3 (`benchmark/inputs/queries/` và `benchmark/inputs/forms/`), 30 object mỗi thư mục; FORMS có 3.704.656 byte input.
- Kịch bản lỗi (`benchmark/error_scenarios.py`) chạy trên input riêng ở `evidence/w4/sv1/error-inputs/`, tạo ngoài `samples/`, không tính vào 30 file, không tính vào accuracy và latency. Mỗi kịch bản gọi đúng một lần, không retry.
- Load test một vòng 5 request sync song song chạy sau khi đo xong 30 file, trên 5 file 1 trang khác nhau.
- Mọi phép so sánh Queries và FORMS dùng cùng thang đo; riêng confidence của hai feature có nguồn khác nhau nên chỉ mô tả, không kết luận feature nào chắc chắn hơn.

### 5.4 Kiểm tra cấu trúc kết quả FORMS

`benchmark/forms_extract.py` đọc block `KEY_VALUE_SET` trong raw FORMS và tách hai loại block theo `EntityTypes`: KEY và VALUE. Mỗi cặp KEY/VALUE được xác định qua quan hệ `VALUE` của block KEY. KEY không có VALUE và VALUE không có KEY được ghi vào `benchmark/results/forms-structural-errors.csv`. Giá trị của cặp lấy từ các block `WORD` là con của block VALUE. `pair_confidence` bằng giá trị nhỏ hơn giữa confidence của KEY và confidence của VALUE.

Ghép cặp với ground truth theo thứ tự ưu tiên: khớp `exact` trước, sau đó mới ghép theo thứ tự xuất hiện. Kết quả có 319 cặp `exact`, 0 cặp ghép theo thứ tự. Cặp không map được vào field nào nằm trong `benchmark/results/forms-unmapped-keys.csv`; cặp dư nằm trong `benchmark/results/forms-extra-pairs.csv`. Hai loại này không được tính là đúng hay sai trong accuracy và coverage.

Kiểm tra 5 cặp đầu mỗi file (mục 7.1 của protocol) chạy trên 150 cặp của 30 file: 134 cặp khớp, 16 cặp lệch ở 14 file. Lần chạy `score.py --feature forms` đầu tiên dừng với exit code 2, chỉ ghi `benchmark/results/forms-first5-check.csv`. Cả 16 cặp lệch đều là key thật nhưng nằm ngoài 50 nhãn của bảng: `To:` 10 cặp, `SERVICE AGREEMENT NO.` 4 cặp, `This agreement is made on` 2 cặp. Sau khi đối chiếu thứ tự `CHILD` trong raw, lần chạy lại với `--ack-first5-warnings` trả exit 0; 16 cặp lệch được ghi vào `parse_warnings`. `benchmark/forms-key-map.csv` giữ nguyên 50 nhãn.

Kiểm tra schema Confidence (mục 7.5 của protocol) chạy trên cả 439 cặp KEY-VALUE của 30 raw: 439 block KEY, 439 block VALUE và 2.735 block WORD con đều có `Confidence` dạng số trong khoảng 0 đến 100, không thiếu block nào. Kết quả ghi ở `benchmark/results/forms-confidence-schema.csv`; `forms-confidence-evidence.csv` không có dòng nào. Trong 439 cặp, `key_confidence` bằng `value_confidence` ở tất cả 439 cặp.

| Kiểm tra | Kết quả |
|---|---|
| Cặp ghép được với ground truth | 319 cặp, tất cả `exact`, 0 cặp ghép theo thứ tự |
| Cặp KEY/VALUE trong 30 raw | 439, gồm 319 cặp map được và 120 cặp unmapped |
| Extra pair | 0 |
| Lỗi cấu trúc KEY/VALUE | 0 |
| Kiểm tra 5 cặp đầu mỗi file | 150 cặp: 134 khớp, 16 lệch ở 14 file, đều ngoài bảng nhãn |
| Schema Confidence | 439 KEY, 439 VALUE, 2.735 WORD: 0 block thiếu hoặc sai kiểu, 90/90 nhóm đạt |

### 5.5 Hạn chế của phương pháp

- Mẫu 30 file tổng hợp tiếng Anh, 9 loại, mỗi loại 3 đến 4 file; không đại diện cho giấy tờ thật, giấy tờ tiếng Việt hay các loại tài liệu ngoài 9 loại trên.
- Mỗi feature đo trong một phiên, một region, một tài khoản; Queries và FORMS đo ở hai ngày khác nhau (30/12 và 31/12/2026).
- Benchmark gọi SDK trực tiếp nên latency không gồm API Gateway, Lambda, S3 upload và mạng của người dùng cuối; thời gian async phụ thuộc thời gian chờ 1 giây giữa các lần poll.
- Benchmark gọi sync cho PDF 1 trang, khác backend xếp mọi PDF vào async; benchmark gửi `Pages: ["*"]` cho async, khác backend hiện tại.
- 120 cặp unmapped và 16 cặp lệch ở kiểm tra 5 cặp đầu là giới hạn của bảng nhãn 50 dòng, không ảnh hưởng accuracy và coverage.
- Confidence FORMS là giá trị nhỏ hơn của KEY và VALUE, không phải xác suất câu trả lời đúng; không có slot FORMS nào dưới ngưỡng 80 nên không thể kiểm tra ngưỡng cảnh báo cho FORMS trên mẫu này.
- Ground truth được kiểm bằng mắt ở một phần, chưa có người thứ hai đọc độc lập toàn bộ 320 slot.
- N = 30, kết quả mang tính mô tả, không có kiểm định giả thuyết và không suy rộng ra ngoài 30 file.
- Benchmark so sánh hai feature AnalyzeDocument với nhau; chưa có số đo nhập tay để đối chiếu, nên phần đo hiệu quả tự động hoá so với nhập liệu thủ công trong đề cương B3 chưa có dữ liệu.
- Chi phí từng lần gọi Textract trong benchmark không được đo; mục 8 chỉ có chi phí theo kỳ từ Cost Explorer.

## 6. Kết quả

### 6.1 Tổng quan độ chính xác và độ phủ

Cả hai feature chạy xong 30/30 file, không file nào lỗi, không retry. Queries đúng 307/319 slot, FORMS đúng 319/319 slot. Chênh lệch 12 slot nằm đúng ở 12 slot Queries sai hoặc trống, FORMS đều trả lời đúng cả 12.

| Chỉ số | Queries | FORMS |
|---|---|---|
| Slot chấm được | 319 | 319 |
| Đúng | 307 | 319 |
| Sai | 6 | 0 |
| Trống | 6 | 0 |
| Đã trả lời | 313 | 319 |
| Accuracy | 307/319 (96.2%) | 319/319 (100.0%) |
| Coverage | 313/319 (98.1%) | 319/319 (100.0%) |
| Đúng/đã trả lời | 307/313 (98.1%) | 319/319 (100.0%) |

![Hình 1. Accuracy và coverage tổng của Queries và FORMS trên 319 slot](figures/fig1-overall.png)

Hình 1 vẽ accuracy và coverage theo đúng số trong `benchmark/results/queries-slots.csv` và `benchmark/results/forms-slots.csv`.

12 slot Queries sai hoặc trống, kèm câu trả lời và confidence của FORMS:

| File | Field | Queries trả lời | Conf Queries | FORMS trả lời | Conf FORMS |
|---|---|---|---|---|---|
| employment-contract-01.pdf | salary_payment_date | `Day 4` | 62.0 | `Day 4 of each month` | 95.19 |
| employment-contract-02.pdf | salary_payment_date | `Day 6` | 60.0 | `Day 6 of each month` | 95.26 |
| employment-contract-03.pdf | salary_payment_date | `Day 6` | 60.0 | `Day 6 of each month` | 95.25 |
| lease-agreement-01.pdf | rent_payment_date | `Day 5` | 74.0 | `Day 5 of each month` | 94.26 |
| lease-agreement-04.pdf | rent_payment_date | `Day 3` | 54.0 | `Day 3 of each month` | 95.14 |
| sale-contract-01.pdf | address (alias `seller_address`) | `144 Phan Xich Long, Thu Duc City, Ho Chi Minh City` | 94.0 | `389 Cach Mang Thang Tam, District 1, Ho Chi Minh City` | 85.66 |
| payment-request-01.pdf | full_name | Trống | | `Daniel Moore` | 94.92 |
| payment-request-02.jpg | full_name | Trống | | `Ashley Thomas` | 95.03 |
| payment-request-03.jpg | full_name | Trống | | `Chloe Anderson` | 95.15 |
| transfer-request-01.jpg | start_date | Trống | | `10/16/2026` | 95.24 |
| transfer-request-02.jpg | start_date | Trống | | `06/06/2026` | 95.20 |
| transfer-request-03.jpg | start_date | Trống | | `07/20/2026` | 95.19 |

Năm slot ngày tháng của Queries bị cắt còn `Day N` và bỏ phần `of each month`. Với `sale-contract-01.pdf`, query địa chỉ người bán nhận hai kết quả: trang 2 confidence 94.0 là địa chỉ giao hàng, sai; trang 1 confidence 87.0 đúng ground truth, nhưng quy tắc chọn confidence cao nhất lấy trang 2. Raw FORMS có hai cặp `Address:`: người bán 85.66 đúng ground truth và người mua `144 Phan Xich Long, Thu Duc City, Ho Chi Minh City`; cả hai đều đúng vai trò trong tài liệu. Sáu slot trống của Queries đều thuộc file gọi sync (JPG hoặc PDF 1 trang); raw FORMS có cặp tương ứng (`Full name:` và `Start date:`).

### 6.2 Kết quả theo loại tài liệu

| Loại tài liệu | File | Slot | Queries đúng | Queries accuracy | FORMS đúng | FORMS accuracy |
|---|---|---|---|---|---|---|
| lease-agreement | 4 | 55 | 53 | 53/55 (96.4%) | 55 | 55/55 (100.0%) |
| employment-contract | 3 | 54 | 51 | 51/54 (94.4%) | 54 | 54/54 (100.0%) |
| service-contract | 4 | 44 | 44 | 44/44 (100.0%) | 44 | 44/44 (100.0%) |
| sale-contract | 3 | 42 | 41 | 41/42 (97.6%) | 42 | 42/42 (100.0%) |
| staff-id-replacement | 4 | 28 | 28 | 28/28 (100.0%) | 28 | 28/28 (100.0%) |
| leave-application | 3 | 27 | 27 | 27/27 (100.0%) | 27 | 27/27 (100.0%) |
| payment-request | 3 | 24 | 21 | 21/24 (87.5%) | 24 | 24/24 (100.0%) |
| transfer-request | 3 | 24 | 21 | 21/24 (87.5%) | 24 | 24/24 (100.0%) |
| student-confirmation | 3 | 21 | 21 | 21/21 (100.0%) | 21 | 21/21 (100.0%) |
| Tổng | 30 | 319 | 307 | 307/319 (96.2%) | 319 | 319/319 (100.0%) |

![Hình 2. Accuracy theo loại tài liệu](figures/fig2-doc-type.png)

FORMS đạt 319/319 ở cả 9 loại. Queries dưới 100% ở 5 loại: payment-request và transfer-request (21/24 mỗi loại, do 3 slot `full_name` và 3 slot `start_date` trống), employment-contract (51/54, do 3 slot `salary_payment_date` bị cắt), lease-agreement (53/55, do 2 slot `rent_payment_date` bị cắt) và sale-contract (41/42, do 1 slot địa chỉ). Coverage của Queries theo loại: payment-request 21/24 (87.5%), transfer-request 21/24 (87.5%), 7 loại còn lại 100%.

### 6.3 Kết quả theo định dạng và trang

Theo định dạng file:

| Định dạng | File | Slot | Queries đúng / sai / trống | Queries accuracy | Queries coverage | FORMS đúng | FORMS accuracy |
|---|---|---|---|---|---|---|---|
| PDF | 21 | 249 | 242 / 6 / 1 | 242/249 (97.2%) | 248/249 (99.6%) | 249 | 249/249 (100.0%) |
| JPG | 9 | 70 | 65 / 0 / 5 | 65/70 (92.9%) | 65/70 (92.9%) | 70 | 70/70 (100.0%) |

Toàn bộ 6 slot sai của Queries nằm ở PDF. Trong 6 slot trống có 1 slot PDF (`payment-request-01.pdf`) và 5 slot JPG.

Theo trang ground truth:

| Trang ground truth | Slot | Queries đúng / sai / trống | Queries accuracy | Queries coverage | FORMS đúng | FORMS accuracy |
|---|---|---|---|---|---|---|
| Trang 1 | 266 | 259 / 1 / 6 | 259/266 (97.4%) | 260/266 (97.7%) | 266 | 266/266 (100.0%) |
| Trang 2 | 53 | 48 / 5 / 0 | 48/53 (90.6%) | 53/53 (100.0%) | 53 | 53/53 (100.0%) |

Slot ở trang 2 chỉ có ở employment-contract (21), lease-agreement (20) và sale-contract (12). Năm slot sai ở trang 2 đều là `Day N`; slot sai còn lại ở trang 1 là `sale-contract-01.pdf` / `address` (alias `seller_address`) nhưng kết quả được lấy từ trang 2. Cả 6 slot trống nằm ở trang 1.

Theo đường gọi:

| Đường gọi | File | Slot | Queries accuracy | Queries coverage | FORMS accuracy |
|---|---|---|---|---|---|
| Sync 1 trang | 20 | 168 | 162/168 (96.4%) | 162/168 (96.4%) | 168/168 (100.0%) |
| Async nhiều trang | 10 | 151 | 145/151 (96.0%) | 151/151 (100.0%) | 151/151 (100.0%) |

Cột `page` trong `queries-slots.csv` và `forms-slots.csv` là 0 với 168 slot sync vì block sync không có trường `Page`; các bảng theo trang ở trên dùng `gt_page`. Với 10 file async, `next_token_pages` bằng 0 ở cả 10 file, tức mỗi lần gọi `GetDocumentAnalysis` không cần lấy thêm trang kết quả.

Theo field: 45/50 field của Queries đạt 100%. Năm field dưới 100% là `address` 23/24 (95.8%), `full_name` 20/23 (87.0%), `rent_payment_date` 2/4 (50.0%), `salary_payment_date` 0/3 (0.0%), `start_date` 7/10 (70.0%). FORMS đạt 100% ở cả 50 field. Các field có nhiều slot nhất: `address` 24, `full_name` 23, `tax_id` 21, `authorized_representative` 21, `company_name` 17, `date_of_birth` 16, `id_number` 14.

![Hình 6. Accuracy theo định dạng và trang ground truth](figures/fig6-format-page.png)

### 6.4 Phân bố confidence

| Chỉ số | Queries | FORMS |
|---|---|---|
| Số slot có confidence | 313 | 319 |
| Số slot thiếu confidence | 0 | 0 |
| Mean toàn bộ | 96.08 (n = 313) | 94.81 (n = 319) |
| Median toàn bộ | 99.00 | 95.05 |
| Min | 51.00 | 80.00 |
| Max | 100.00 | 95.67 |
| Mean khi đúng | 96.64 (n = 307) | 94.81 (n = 319) |
| Median khi đúng | 99.00 | 95.05 |
| Mean khi sai | 67.33 (n = 6) | không có slot sai |
| Median khi sai | 61.00 | không có slot sai |
| `false_high_rate` (sai có confidence từ 80) | 1/6 (16.7%) | 0/0 |
| `missed_low_rate` (đúng có confidence dưới 80) | 8/307 (2.6%) | 0/319 (0.0%) |
| Slot có confidence dưới 80 | 13 | 0 |

![Hình 3. Phân bố confidence của Queries và FORMS theo ngưỡng 80](figures/fig3-confidence.png)

Bốn slot FORMS thấp nhất: `employment-contract-02.pdf` `address` 80.00, `sale-contract-03.pdf` `address` 80.00, `employment-contract-03.pdf` `address` 84.51, `sale-contract-01.pdf` `address` 85.66. Hai slot đúng bằng 80.00. Bốn slot thấp nhất đều là `address`; slot không phải `address` thấp nhất là `reason` của `leave-application-01.jpg` với 89.97. Không slot FORMS nào dưới 80 nên không có slot nào bị cảnh báo theo ngưỡng mặc định.

Nếu chỉ giữ câu trả lời có confidence từ 80 trở lên thì FORMS giữ nguyên 319/319 slot. Queries mất 13 slot (8 slot đúng và 5 slot sai), còn 300 slot, trong đó 299 đúng và 1 sai; accuracy 299/300 (99.7%), coverage 300/319 (94.0%). Slot sai duy nhất còn lại sau lọc là `sale-contract-01.pdf` / `address` (alias `seller_address`) với confidence 94.0. Năm slot sai bị loại có confidence 62.0, 60.0, 60.0, 74.0 và 54.0. Tám slot đúng bị loại: `rent_payment_date` của `lease-agreement-02.pdf` (53.0) và `lease-agreement-03.pdf` (51.0); 3 slot `number_of_leave_days` (73.0, 72.0, 73.0); `address` (alias `party_a_address`, 73.0) và `payment_date` (66.0) của `service-agreement-01.pdf`; `address` (alias `party_a_address`, 79.0) của `service-contract-03.pdf`.

Hai lưu ý lấy nguyên văn từ báo cáo kết quả: "Hai thang đo này không cùng nguồn nên so sánh mean chỉ để mô tả, không kết luận feature nào chắc chắn hơn từ con số confidence." và "Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế."

### 6.5 Thời gian xử lý

| Đường gọi | Chỉ số | Queries | FORMS |
|---|---|---|---|
| Sync | n | 20 | 20 |
| Sync | Mean | 2.69 s | 2.77 s |
| Sync | Median | 2.59 s | 2.86 s |
| Sync | Min | 1.95 s | 2.05 s |
| Sync | Max | 3.92 s | 3.68 s |
| Async | n | 10 | 10 |
| Async | Mean | 7.97 s | 5.81 s |
| Async | Median | 5.57 s | 5.46 s |
| Async | Min | 4.84 s | 4.62 s |
| Async | Max | 22.31 s | 8.86 s |
| Tổng 30 file | Tổng latency | 133.43 s | 113.61 s |
| Tổng 30 file | Sync | 53.77 s | 55.50 s |
| Tổng 30 file | Async | 79.66 s | 58.11 s |
| Tổng 30 file | Số lần gọi Textract | 86 | 70 |

![Hình 4. Latency trung bình theo đường gọi, kèm median và khoảng min-max](figures/fig4-latency-route.png)

Sync: tổng thời gian FORMS 55.50 s, Queries 53.77 s, chênh 1.73 s trên 20 file. Chia theo định dạng, FORMS PDF 1 trang có mean 3.09 s (min 2.63, max 3.68, n = 11), FORMS JPG mean 2.40 s (min 2.05, max 3.05, n = 9); Queries PDF 1 trang mean 3.14 s (min 2.58, max 3.92, n = 11), Queries JPG mean 2.14 s (min 1.95, max 2.29, n = 9). Khoảng cách PDF so với JPG là 0.69 s ở FORMS và 1.00 s ở Queries. So từng file sync, FORMS nhanh hơn ở 7 file và chậm hơn ở 13 file; tỷ lệ FORMS/Queries từ 0.75 (`student-confirmation-01.pdf`, 3.48 s xuống 2.63 s) đến 1.44 (`payment-request-02.jpg`, 2.13 s lên 3.05 s).

Async: FORMS có mean 5.81 s, ngắn hơn 7.97 s của Queries. FORMS dùng 50 lần gọi async (10 `StartDocumentAnalysis` và 40 `GetDocumentAnalysis`) trong 58.11 s: 23.01 s ở các lần Get, 30.00 s ở 30 khoảng chờ 1 giây, 5.10 s còn lại ở Start và phần khác; thời gian chờ chiếm 51.6%. Queries dùng 66 lần gọi (10 Start, 56 Get) trong 79.66 s: 46.0 s ở 46 khoảng chờ (57.7%) và 28.48 s ở các lần Get. FORMS async ngắn hơn Queries 21.55 s chủ yếu do ít lần poll hơn (40 lần Get so với 56).

| File async | Poll | Thời gian poll (s) | Trang NextToken | Số lần gọi API | Latency FORMS (s) |
|---|---|---|---|---|---|
| employment-contract-01.pdf | 6 | 2.55 | 0 | 7 | 8.86 |
| employment-contract-02.pdf | 4 | 2.77 | 0 | 5 | 6.17 |
| employment-contract-03.pdf | 4 | 2.01 | 0 | 5 | 5.44 |
| lease-agreement-01.pdf | 4 | 2.84 | 0 | 5 | 6.23 |
| lease-agreement-02.pdf | 4 | 2.04 | 0 | 5 | 5.48 |
| lease-agreement-03.pdf | 3 | 2.22 | 0 | 4 | 4.62 |
| lease-agreement-04.pdf | 4 | 2.19 | 0 | 5 | 5.62 |
| sale-contract-01.pdf | 4 | 1.89 | 0 | 5 | 5.36 |
| sale-contract-02.pdf | 3 | 2.48 | 0 | 4 | 4.89 |
| sale-contract-03.pdf | 4 | 2.01 | 0 | 5 | 5.43 |

Theo loại tài liệu ở đường async, FORMS: employment-contract n = 3, mean 6.83 s, median 6.17 s; lease-agreement n = 4, mean 5.49 s, median 5.55 s; sale-contract n = 3, mean 5.23 s, median 5.36 s. Chín file async còn lại (trừ `employment-contract-01.pdf`) nằm trong khoảng 4.62 s đến 6.23 s. Queries: employment-contract n = 3, mean 13.18 s, median 9.80 s; lease-agreement n = 4, mean 6.27 s, median 5.56 s; sale-contract n = 3, mean 5.01 s, median 4.87 s. File `employment-contract-01.pdf` của Queries mất 22.31 s với 16 lần Get, 15 khoảng chờ và 5.90 s ở các lần Get; FORMS mất 8.86 s với 6 lần poll và 2.55 s ở các lần poll. Các file async còn lại của Queries nằm trong khoảng 4.84 s đến 9.80 s.

![Hình 5. Latency async từng file của Queries và FORMS](figures/fig5-async-per-file.png)

So từng file async, FORMS nhanh hơn ở 7 file và chậm hơn ở 3 file: `lease-agreement-01.pdf` 5.32 s lên 6.23 s, `sale-contract-01.pdf` 4.87 s lên 5.36 s, `sale-contract-03.pdf` 4.84 s lên 5.43 s. Mức giảm lớn nhất ở `employment-contract-01.pdf`, từ 22.31 s xuống 8.86 s. Khoảng thời gian sync và async của FORMS chồng nhau 41.93 s; từ file đầu đến file cuối mất 2 phút 31 giây; tổng thời gian gọi của 30 file là 113.61 s, vì các khoảng chờ async và các lần gọi sync diễn ra xen kẽ trong cùng cửa sổ.

Hai lần đo cách nhau một ngày. Báo cáo FORMS ghi: "Đây không phải thí nghiệm đối chứng xen kẽ; khi so sánh trực tiếp phải đọc kèm hai mốc thời gian trong bảng."

### 6.6 Cặp KEY/VALUE ngoài bảng nhãn

Trong 439 cặp KEY/VALUE của 30 raw FORMS, 319 cặp map được vào 50 field và 120 cặp còn lại không được tính vào accuracy hay coverage. Chi tiết ở `benchmark/results/forms-unmapped-keys.csv`:

| Nhóm | Số cặp | Ghi chú |
|---|---|---|
| `key_not_in_map` | 118 | 31 key chuẩn hoá khác nhau, ngoài 50 nhãn |
| `field_not_in_doc_type` | 2 | Key `REASON` ở transfer-request, không thuộc field của loại này |
| Tổng cộng | 120 | Trong đó 58 cặp có value rỗng sau chuẩn hoá |

Các nhóm lớn: chữ ký (`(Sign and print full name)` và biến thể) 34 cặp, 31 cặp rỗng giá trị; `ARTICLE ...` 21 cặp, không cặp nào rỗng; `To:` 10 cặp với giá trị Human Resources Department (4), Board of Directors and Human Resources Department (3), Board of Directors (3); `REASON` 2 cặp ở `transfer-request-01.jpg` (key confidence 64.53) và `transfer-request-02.jpg` (59.02); 53 cặp khác, 27 cặp rỗng, gồm các key như `Applicant`, `Requester`, `Chief Accountant`, `LESSOR`, `LESSEE`, `SELLER`, `BUYER`, `SERVICE AGREEMENT NO.`, `reason for application`, `attached documents`, `representative of party b`, `of the`, `The lessor agrees to let the lessee use`.

Theo loại tài liệu, số cặp unmapped: service-contract 30, lease-agreement 22, staff-id-replacement 16, sale-contract 13, transfer-request 11, employment-contract 8, payment-request 8, leave-application 6, student-confirmation 6; file nào cũng có ít nhất 1 cặp.

Kiểm tra 5 cặp đầu mỗi file:

| Key lệch | Số cặp | File |
|---|---|---|
| `To:` | 10 | leave-application-01.jpg, leave-application-02.pdf, leave-application-03.pdf, staff-id-replacement-01.jpg, staff-id-replacement-02.pdf, staff-id-replacement-03.jpg, staff-id-replacement-04.pdf, transfer-request-01.jpg, transfer-request-02.jpg, transfer-request-03.jpg |
| `SERVICE AGREEMENT NO.` | 4 | service-agreement-01.pdf, service-contract-01.pdf, service-contract-02.pdf, service-contract-03.pdf |
| `This agreement is made on` | 2 | service-contract-01.pdf, service-contract-03.pdf |

Tổng 150 cặp kiểm: 134 cặp khớp, 16 cặp lệch ở 14 file (`service-contract-01.pdf` và `service-contract-03.pdf` mỗi file lệch 2 cặp). Cả 16 cặp là key thật nằm ngoài bảng nhãn; không cặp nào trong nhóm này vào accuracy.

`benchmark/results/forms-extra-pairs.csv` và `benchmark/results/forms-structural-errors.csv` chỉ có dòng tiêu đề, tức không có extra pair và không có lỗi cấu trúc. Slot bị loại `lease-agreement-01.pdf` / `lessee_address` có 1 dòng trong `benchmark/results/forms-excluded.csv`: raw FORMS chỉ có một cặp địa chỉ `220 Cach Mang Thang Tam Street, District 10, Ho Chi Minh City` cho `address` lần 1. Hai file có field trùng được ghép đủ cặp: ví dụ `service-contract-02.pdf` có hai cặp `company_name` với pair_confidence 94.94 và 95.10, cả hai ghép `exact`.

### 6.7 Nhận xét so sánh

Trên 30 mẫu, FORMS trả lời đủ 319/319 slot và đúng cả 319, gồm 12 slot Queries sai hoặc trống. Các lỗi Queries có dạng rõ: cắt cụm ngày tháng (`Day N` thay vì `Day N of each month`), lấy nhầm một trong hai địa chỉ cùng tên field, và bỏ trống `full_name` hoặc `start_date` khi tài liệu 1 trang gọi sync dù raw có dòng chứa giá trị. FORMS lấy được các giá trị này vì đọc trực tiếp cặp KEY/VALUE trong tài liệu.

Confidence Queries phân tách được phần lớn lỗi nhưng còn sai sót hai chiều. Năm trong sáu slot sai có confidence dưới 80 và nằm trong 13 slot dưới ngưỡng; ngược lại 8 slot đúng cũng dưới 80 nên bị cảnh báo nhầm. Một slot sai có confidence 94.0, cao hơn nhiều slot đúng. Lọc theo ngưỡng 80 đưa accuracy Queries từ 96.2% lên 99.7% nhưng coverage giảm còn 94.0%. Với FORMS, mọi slot đều từ 80.00 trở lên nên ngưỡng 80 không kích hoạt cảnh báo nào và chưa kiểm tra được độ hữu ích của ngưỡng cho feature này.

Latency sync gần nhau (mean 2.69 s so với 2.77 s). Ở async, FORMS có mean thấp hơn (5.81 s so với 7.97 s) nhờ ít lần poll hơn, khác biệt lớn nhất ở `employment-contract-01.pdf` (22.31 s xuống 8.86 s). Tuy vậy FORMS chậm hơn Queries ở 13/20 file sync và ở 3/10 file async, và hai feature được đo ở hai ngày khác nhau, nên chênh lệch latency chỉ mô tả cho 30 file này.

Nếu dùng FORMS, cần xử lý thêm 120 cặp ngoài bảng nhãn và mở rộng bảng key cho các mẫu khác. Kết quả 100% của FORMS đến từ 30 mẫu tổng hợp tiếng Anh, mỗi loại 3 đến 4 file; chưa đủ để kết luận cho giấy tờ thật, giấy tờ tiếng Việt hay các loại tài liệu khác.

## 7. Kiểm thử và monitoring

### 7.1 Unit test

Lệnh chạy và kết quả thực tế ngày 31/12/2026:

```
python -X utf8 -m pytest -q benchmark/test_forms.py benchmark/test_score.py benchmark/test_plan.py benchmark/test_charts.py src/backend/test_query_parser.py
81 passed, 3 subtests passed in 2.98s
```

| File test | Số test | Nội dung |
|---|---|---|
| `benchmark/test_forms.py` | 33 | Chuẩn hoá key/value, ghép cặp theo quan hệ `VALUE`, KEY không VALUE, VALUE không KEY, trùng VALUE, schema Confidence, kiểm tra 5 cặp đầu (stop exit 2, `--ack-first5-warnings`), `map_pairs_to_fields`, `match_file_pairs` (exact trước, thứ tự sau, GT trùng giá trị, casefold và exact_case), end-to-end `score.main --feature forms` trên raw tổng hợp, fake Textract cho `run_sync`, `run_async`, `run_one`, `build_raw`, `plan_table` |
| `benchmark/test_score.py` | 20 | Chấm điểm Queries, chuẩn hoá, phân loại đúng/sai/trống, tổng hợp chỉ số |
| `benchmark/test_plan.py` | 5 | Lập kế hoạch file và route sync/async |
| `benchmark/test_charts.py` | 18 | Đọc CSV thật `queries-slots.csv`, `forms-slots.csv`, `queries-timing.csv`, `forms-timing.csv`; kiểm tra số liệu tổng hợp dùng cho 6 biểu đồ |
| `src/backend/test_query_parser.py` | 5 | Chọn kết quả Queries theo confidence, theo trang, câu trả lời rỗng trả null |

Các test benchmark dùng fake Textract client, không gọi AWS. `test_charts.py` đọc CSV thật và không sửa các file ảnh PNG.

Test frontend chạy bằng Node v24.19.0:

```
node src/web/test-api-client.js
Real API client and Mock API tests passed.

node src/web/test-ui-mode.js
Mock and Live UI initialization tests passed.
```

Tổng cộng 81 test pytest và 2 bộ test Node chạy pass. Repo chưa có test tự động cho CloudFormation template hay cho hạ tầng đã deploy; phần đó kiểm bằng lần deploy thật ở tuần 3.

### 7.2 Kịch bản lỗi

`benchmark/error_scenarios.py` chạy 6 kịch bản trên input riêng, mỗi kịch bản một lần, không retry. Bảng kết quả ở `benchmark/results/queries-error-scenarios.csv`:

| Kịch bản | Input | API và kết quả | Mã lỗi | Số lần gọi |
|---|---|---|---|---|
| `bad_format_txt` | `not-a-document.txt` (45 byte) | `AnalyzeDocument` 1 query từ chối | `UnsupportedDocumentException`, HTTP 400, "Request has unsupported document format" | 1 |
| `bad_format_fake_pdf` | `fake-document.pdf` (61 byte) | `AnalyzeDocument` 1 query từ chối | `UnsupportedDocumentException`, HTTP 400 | 1 |
| `empty_file` | `empty-file.pdf` (0 byte) | `AnalyzeDocument` 1 query từ chối | `UnsupportedDocumentException`, HTTP 400 | 1 |
| `sync_multipage` | `synthetic-2page.pdf` (1.675 byte) | `AnalyzeDocument` từ chối | `UnsupportedDocumentException`, HTTP 400 | 1 |
| `query_limit_sync` | `synthetic-1page.pdf` (1.069 byte), 16 query | `AnalyzeDocument` từ chối | `InvalidParameterException`, HTTP 400, "Number of queries exceeds limit." | 1 |
| `query_limit_async` | `synthetic-2page.pdf`, 31 query | `StartDocumentAnalysis` nhận job rồi job thất bại; 2 lần `GetDocumentAnalysis` | Job `FAILED`, `INVALID_REQUEST_PARAMETER`, không có HTTP | 3 (1 Start, 2 Get) |

Lần chạy đầu bị misfire: script gửi 0 query nên 4 kịch bản file nhận `InvalidParameterException`, HTTP 400, "QueriesConfig must be used with QUERIES FeatureType." Bảng misfire giữ ở `benchmark/results/queries-error-scenarios-misfire.csv` (8 lần gọi). Script được sửa để gửi kèm 1 query hợp lệ (commit `c8876dd`), chạy lại được bảng trên (8 lần gọi). Tổng thứ tự lỗi xảy ra trong ngày 30/12/2026: benchmark sync xong lúc 11:59:38 UTC, misfire 12:00:50 đến 12:00:58 UTC, load test 12:06:01 đến 12:06:06 UTC, lần chạy lỗi hợp lệ 12:07:32 đến 12:07:42 UTC. Hai lần chạy lỗi cộng 16 lần gọi.

Kết quả cho thấy Textract từ chối file sai định dạng, file rỗng và PDF nhiều trang gọi sync ngay ở bước gọi API; vượt 15 query sync bị từ chối ngay, còn vượt 30 query async thì job được nhận rồi mới chuyển `FAILED` với `INVALID_REQUEST_PARAMETER`.

### 7.3 Load test

Một vòng gồm 5 request sync song song trên 5 file 1 trang, chạy lúc 12:06:01.894 UTC đến 12:06:06.513 UTC ngày 30/12/2026, region `us-east-1`. Kết quả ở `benchmark/results/queries-load-test.csv` và `queries-load-test-summary.json`:

| File | Số query | Latency chạy song song (s) | Latency chạy tuần tự (s) | Tỷ lệ |
|---|---|---|---|---|
| leave-application-02.pdf | 9 | 3.79 | 2.89 | 1.31 |
| payment-request-01.pdf | 8 | 3.53 | 2.75 | 1.28 |
| service-contract-01.pdf | 11 | 4.61 | 3.30 | 1.40 |
| staff-id-replacement-02.pdf | 7 | 3.54 | 3.04 | 1.17 |
| student-confirmation-01.pdf | 7 | 3.66 | 3.48 | 1.05 |

Kết quả: 5/5 request trả HTTP 200, 0 lỗi, 0 throttle; thời gian tường của cả vòng 4.61 s; lý do dừng "hoan tat mot vong". Tổng latency tuần tự 15.45 s, tổng latency từng request khi chạy song song 19.13 s; cả 5 request đều chậm hơn khi chạy song song, tỷ lệ 1.05 đến 1.40 lần. Script tự dừng nếu gặp `ThrottlingException` hoặc HTTP 429. Với một vòng 5 request, kết quả này chỉ mô tả thời điểm đo, không phải kết luận về giới hạn tải của tài khoản.

### 7.4 Monitoring

Monitoring được dựng ở tuần 3 trên tài khoản SV2 (975050051635), ghi trong worklog `docs/worklog/sv2-tuan-3.md` ngày 23/12/2026 và commit `0d9cba1`:

- CloudWatch Logs: log group `/aws/lambda/idp-api`, retention 14 ngày. Log ghi `docId` để lọc và truy vết một tài liệu qua các bước tạo, phân tích, poll và hoàn tất; bằng chứng `evidence/w3/sv2/01-cloudwatch-logs-docid.jpg`.
- CloudWatch dashboard `idp-sv2-week3` với 3 widget Invocation, Errors, Duration, dimension `FunctionName=idp-api`; bằng chứng `evidence/w3/sv2/02-cloudwatch-dashboard.jpg`.
- Alarm `idp-lambda-errors-alarm`: metric Errors, điều kiện lớn hơn 0, 1 datapoint.
- Alarm `idp-lambda-duration-alarm`: metric Duration, điều kiện lớn hơn 23.200 ms, 1 datapoint.
- Bằng chứng tạo alarm: `evidence/w3/sv2/03-cloudwatch-alarms-created.jpg`; sau một request hợp lệ, trạng thái alarm chuyển từ `INSUFFICIENT_DATA` sang `OK`, bằng chứng `evidence/w3/sv2/11-cloudwatch-alarms-ok.jpg`.

Dashboard và hai alarm được tạo trên console, không có trong `infra/template.yaml`, nên deploy lại template không tạo lại chúng. Hai alarm không có action gửi thông báo (không gắn SNS). Dashboard theo dõi Lambda `idp-api`; các lần gọi SDK trực tiếp của benchmark tuần 4 không đi qua Lambda nên không xuất hiện trên dashboard này. Phần đo hiệu năng theo tải của backend chỉ có một vòng load test ghi ở mục 7.3, chạy trực tiếp SDK, chưa qua API Gateway.

### 7.5 Kết quả các lần chạy thật

Tuần 2 (17/12/2026, Lambda `idp-api` trên tài khoản SV1 382009256711): các nhánh lỗi trả 415 `UNSUPPORTED_TYPE`, 400 `BAD_REQUEST`, 400 `UPLOAD_NOT_FOUND`, 404 `NOT_FOUND`, 409 `CONFLICT`, 413 `FILE_TOO_LARGE` với PDF 6 MB; gọi lại từ trạng thái `DONE` và `FAILED`; tài liệu `FAILED` với `INTERRUPTED`, `TEXTRACT_FAILED`, `TEXTRACT_TIMEOUT` (PDF 30 trang, lùi `analyzeStartedAt` 1.900 giây). SV2 chạy thật trên tài khoản của mình: JPEG sync và PDF async 202 đến `DONE`, các trường hợp lỗi HTTP 400, 404, 409, 413, 415, 429, 500, UI responsive; bằng chứng `evidence/w2/sv2/01-19`, `29-30`; commit `1ac4f67`, `db8fa4e`.

Tuần 3 (24/12/2026): stack `idp-test` ở trạng thái `CREATE_COMPLETE` lúc 09:23:17.800 UTC với 7 tài nguyên có tag; gọi API thật qua API Gateway: `POST /documents` trả 201 lúc 09:29:15 GMT (`docId` `8ce43091-...`, `status` `CREATED`, `uploadUrl` hết hạn sau 900 s), PUT lên presigned URL trả 200, `POST` analyze trả 200 với `DONE` lúc 09:30:26 GMT; bằng chứng `evidence/w3/sv1/01-stack-create-complete.png`, `03-api-create-201.png`, `04-api-analyze-done.png`; commit `7228f05`, `6bb25d9`, `962f7c4`. Stack được xoá bằng `bash infra/cleanup.sh idp-test us-east-1` cùng ngày; tài nguyên tuần 2 còn lại gồm bảng `idp-documents` (4 item), Lambda `idp-api` và 2 bucket, kiểm bằng `evidence/w3/sv1/05-cleanup-verification.png`, `06-week2-resources-intact.png`.

Tuần 4: hai lần đo 30 file. Queries ngày 30/12/2026 gọi 86 lần, 30/30 file thành công, 0 lỗi, 0 retry, chấm được accuracy 307/319 (96.2%), coverage 313/319 (98.1%). FORMS ngày 31/12/2026 gọi 70 lần, 30/30 file thành công, 0 lỗi, 0 retry, accuracy 319/319 (100.0%), coverage 319/319 (100.0%). Tổng số lần gọi Textract tuần 4 là 177: Queries 86, load test 5, kịch bản lỗi 16 (8 misfire và 8 hợp lệ), FORMS 70; không lần nào gặp `ThrottlingException` hay HTTP 429. Slot bị loại `lease-agreement-01.pdf` / `lessee_address` có câu trả lời Queries confidence 96.0 nhưng không được chấm.

Lỗi gặp trong lần chạy thật tuần 4:

- Lần chạy Queries đầu dừng với `KeyError: 'input_s3_key'` trong `build_raw` sau khi job async của `employment-contract-01.pdf` đã chạy; sửa thành `item["s3_input_key"]` ở commit `53eff32`. Job async của lần chạy lỗi không được tính vào 86 lần gọi.
- Upload raw của `lease-agreement-02.pdf` lên S3 trả `ConnectionClosedError`; file được tải lên tay, `raw_s3_key` trong `queries-timing.csv` để trống cho file này.
- Block sync của Queries không có trường `Page` nên cột `page` bằng 0 ở 168 slot sync; các bảng chia theo trang dùng `gt_page`.
- Lần chấm FORMS đầu dừng với exit code 2 theo kiểm tra 5 cặp đầu; chạy lại với `--ack-first5-warnings` trả exit 0.

Lệnh chạy lại toàn bộ phần đo và chấm:

```
python -X utf8 benchmark/run_forms.py --region us-east-1
python -X utf8 benchmark/score.py --feature forms
python -X utf8 benchmark/score.py --feature forms --ack-first5-warnings
python -X utf8 -m pytest -q benchmark/test_forms.py benchmark/test_score.py benchmark/test_plan.py benchmark/test_charts.py src/backend/test_query_parser.py
```

## 8. Chi phí

Số liệu lấy từ Cost Explorer kỳ 04/12/2026 đến 29/12/2026, region `us-east-1`, file `evidence/w4/sv2/costs.csv`, ghi trong `docs/reports/sv2-tuan-4.md`:

| Dịch vụ | Chi phí (USD) | Tỷ trọng |
|---|---|---|
| Textract | 0.205 | khoảng 81.73% |
| CloudWatch | 0.04530364 | khoảng 18.06% |
| S3 | 0.0003386718 | |
| API Gateway | 0.000147 | |
| DynamoDB | 0.000032625 | |
| KMS | 0.000006 | |
| CloudFormation, Glue, Lambda, SNS | 0 | |
| Tổng theo CSV | 0.2508279368 | 100% |

File CSV có dòng `Service total` và dòng ngày `2026-12-04` trùng tổng; hai dòng này không được cộng thêm vào tổng. Tổng chi phí kỳ báo cáo là 0.2508279368 USD; Textract chiếm khoảng 81.73% và CloudWatch khoảng 18.06%.

Chi phí mỗi tài liệu: Scan bảng `idp-documents` lọc `status = DONE` và `createdAt` từ 04/12/2026 đến 30/12/2026 trả `Count = 6`, `ScannedCount = 9`. Lấy tổng chi phí chia cho 6 được 0.2508279368 / 6 = 0.0418046561 USD, làm tròn 0.0418 USD mỗi tài liệu. Con số này là chi phí trung bình theo region sau khi lọc số tài liệu đã xử lý xong, không phải đơn giá của một lần gọi Textract.

Giới hạn của số liệu chi phí:

- Cost Allocation Tags trả `Access denied` vì tài khoản là payer account, nên không lọc được chi phí theo tag; chưa xác minh được toàn bộ chi phí trong kỳ chỉ thuộc tài nguyên IDP.
- Kỳ báo cáo kết thúc ngày 29/12/2026; các lần gọi benchmark Queries (30/12) và FORMS (31/12) nằm ngoài kỳ, chưa có chi phí cho phần đó.
- Dữ liệu Cost Explorer có độ trễ; số của ngày gần cuối kỳ có thể còn thay đổi khi tải lại.
- Bằng chứng: `evidence/w4/sv2/01-cost-explorer-by-service.jpg`, `02-dynamodb-processed-documents.jpg`, `03-cost-per-document-calculation.jpg`, `04-cost-allocation-tags-access-denied.jpg`, `evidence/w4/sv2/costs.csv`.

Sáu hướng tiết kiệm chi phí ghi trong báo cáo SV2 tuần 4: tránh gọi lại Textract cho cùng một tài liệu; theo dõi số lần gọi và số lần retry; đặt retention cho CloudWatch Logs; đặt vòng đời S3 hoặc dọn file theo kế hoạch; bật Cost Allocation Tags khi có quyền ở payer account; tải lại Cost Explorer sau khi hết độ trễ dữ liệu.

Các việc chi phí còn để ngỏ, giữ nguyên trạng thái trong worklog SV2 tuần 4: ảnh DynamoDB cần xác nhận lại bộ lọc và `Count = 6`; cost allocation tags chưa lọc được; chưa đối chiếu xong mục chi phí với phần benchmark của SV1.

## 9. Lỗi gặp và bài học

Mục này tổng hợp cột "Lỗi gặp và cách sửa" trong sáu worklog tuần 2 đến tuần 4 của hai thành viên: `docs/worklog/sv1-tuan-2.md`, `docs/worklog/sv1-tuan-3.md`, `docs/worklog/sv1-tuan-4.md`, `docs/worklog/sv2-tuan-2.md`, `docs/worklog/sv2-tuan-3.md`, `docs/worklog/sv2-tuan-4.md`. Repo không có worklog tuần 1 nên mục này không có lỗi tuần 1. Danh sách giữ đúng những gì worklog ghi, không thêm lỗi cho đủ số và không gộp một lỗi đã sửa với một giới hạn chưa sửa được. Lỗi đã sửa có commit trong code được ghi ở cột nguồn; giới hạn do quyền của Learner Lab được ghi là giới hạn.

### 9.1 Môi trường và công cụ

| Lỗi gặp | Nguyên nhân | Cách xử lý | Bài học | Nguồn |
|---|---|---|---|---|
| `aws logs tail` không chạy được | AWS CLI trên máy là bản v1, chưa có lệnh `logs tail` | Dùng `aws logs filter-log-events` để đọc log group `/aws/lambda/idp-api` | Kiểm tra lệnh có trong phiên bản CLI đang cài trước khi dùng theo hướng dẫn, ghi lại lệnh thay thế | `sv1-tuan-2.md` |
| `aws dynamodb update-item` nhận JSON bị mất dấu nháy | Truyền JSON trực tiếp qua PowerShell làm hỏng chuỗi trích dẫn | Đưa JSON vào file rồi dùng `--cli-input-json file://` | Với payload JSON nhiều dấu nháy trên PowerShell, dùng file đầu vào thay cho tham số dòng lệnh | `sv1-tuan-2.md` |
| In tiếng Việt bị lỗi mã hoá cp1258 | Console Windows mặc định dùng cp1258, script in chuỗi tiếng Việt ra stdout | Đặt `sys.stdout.reconfigure(encoding="utf-8")` trong `score.py` và `run_queries.py`, sau đó thêm vào `run_forms.py` | Đặt UTF-8 cho stdout trong script chạy trên Windows, không phụ thuộc codepage của máy | `sv1-tuan-4.md`, commit `ebc873f` |
| Không có `cfn-lint` và `sam` CLI | Máy không cài bộ công cụ kiểm và deploy SAM | Viết CloudFormation YAML thuần, kiểm cú pháp và tham chiếu bằng PyYAML (19 resource, 6 method) | Dùng công cụ kiểm có sẵn và ghi rõ template chưa được deploy thật cho đến ngày deploy stack `idp-test` | `sv1-tuan-3.md` |
| Ảnh evidence thiếu Time, Account ID, Region | Lệnh `who` không in gì nên ảnh chụp console thiếu dòng thông tin | Chụp lại toàn màn hình console, kiểm đủ Account ID, Region và giờ tuyệt đối trước khi lưu | Kiểm chuẩn evidence ngay lúc chụp, vì chụp lại tốn thời gian hơn | `sv1-tuan-2.md`, `sv1-tuan-3.md` |

### 9.2 Credential và quyền của Learner Lab

| Lỗi gặp | Nguyên nhân | Cách xử lý | Bài học | Nguồn |
|---|---|---|---|---|
| Credential Learner Lab hết hạn (`ExpiredToken`) | Phiên lab hết hạn ngày 21/12 trước lần deploy đầu, ngày 24/12 trước khi tải raw tuần 2, và ngày 31/12 trước lượt đo FORMS; lần 31/12 STS trả `ExpiredToken`, sau đó `InvalidClientTokenId` | Lấy lại token trong AWS Details, cập nhật `~/.aws/credentials`; ngày 24/12 deploy stack `idp-test` bằng `aws cloudformation package` + `deploy`, kiểm `CREATE_COMPLETE` lúc 2026-12-24T09:23:17Z; các lần chưa có token thì ghi rõ là chưa chạy | Kiểm tra STS trước khi bắt đầu việc dài, ghi rõ phần chưa chạy được thay vì suy đoán kết quả | `sv1-tuan-3.md`, `sv1-tuan-4.md` |
| Không đọc được đầy đủ nội dung IAM policy | `iam:GetPolicy` bị explicit deny trong Learner Lab | Ghi nhận giới hạn, không kết luận đã xác minh Least Privilege | Khi một bước kiểm tra không chạy được, ghi giới hạn và phần còn chưa xác minh, không suy ra từ quyền mặc định | `sv2-tuan-3.md` |
| Cost Allocation Tags báo Access denied | Tài khoản là payer account, quyền quản lý tag không nằm trong Learner Lab | Ghi nhận 0 tag, không lọc được chi phí theo tag; báo cáo nêu rõ chi phí mỗi tài liệu là chi phí trung bình theo region | Nêu phạm vi của con số chi phí khi thiếu dữ liệu phân bổ theo tag | `sv2-tuan-4.md` |
| `PRESIGN_EXPIRES = 900` khác profile 5 phút trong `docs/TASKS.md` | Cấu hình presigned URL trong code là 15 phút, kế hoạch ghi 5 phút | SV2 không tự đổi, ghi lại để nhóm thống nhất | Thay đổi tham số ảnh hưởng hợp đồng thì đưa ra nhóm quyết định, không sửa một phía | `sv2-tuan-3.md` |

### 9.3 Hành vi của dịch vụ AWS

| Lỗi gặp | Nguyên nhân | Cách xử lý | Bài học | Nguồn |
|---|---|---|---|---|
| Ghi `fields` vào DynamoDB báo `TypeError: Float types are not supported. Use Decimal types instead.` | boto3 cho DynamoDB không nhận kiểu float trong item | Thêm `_to_dynamo` chuyển float sang `Decimal` trước khi `update_item`, deploy lại Lambda | Lỗi kiểu dữ liệu của DynamoDB chỉ lộ khi chạy thật; smoke test trên Lambda thật là bước bắt buộc sau unit test | `sv1-tuan-2.md`, commit `40a2bbd` |
| Query async trên PDF nhiều trang chỉ trả kết quả trang 1 | Query không gửi `Pages` nên Textract mặc định trang 1; raw `employment-contract-01.pdf` có đủ 18/18 giá trị trong text nhưng chỉ 13/18 query trả lời | Ghi `Pages: ["*"]` cho PDF nhiều trang trong protocol và bộ đo; ghi chú `_queries_for` của backend chưa gửi `Pages` ở mục 12 | Đọc giá trị mặc định của tham số trong tài liệu API trước khi kết luận feature bỏ sót dữ liệu | `sv1-tuan-4.md` |
| Không bắt được nhánh `TEXTRACT_TIMEOUT` | Job Textract 1 trang xong trước khi GET kịp chạy nên trạng thái không còn `IN_PROGRESS` | Tạo PDF 30 trang, lùi `analyzeStartedAt` 1900 s trên item thật rồi GET, trả `FAILED` `TEXTRACT_TIMEOUT` | Muốn kiểm nhánh timeout phải tạo trạng thái còn `IN_PROGRESS`; thao tác trên dữ liệu thử và ghi rõ cách làm | `sv1-tuan-2.md` |
| `aws s3 rm --recursive` không xoá version cũ | Bucket đã bật versioning nên object cũ và delete marker vẫn còn | Chuyển `infra/cleanup.sh` sang `list-object-versions` và `delete-objects` theo từng `VersionId`, lặp đến khi hết; kiểm cú pháp bằng `bash -n` | Versioning làm thay đổi cách dọn dữ liệu; cleanup phải xoá cả version | `sv1-tuan-3.md` |
| Resource con của API Gateway và `Lambda::Permission` không nhận tag | CloudFormation không hỗ trợ tag cho `Resource`, `Method`, `Deployment` và `Lambda::Permission` | Gắn tag cho 7 tài nguyên hỗ trợ: 2 bucket S3, bảng DynamoDB, log group, Lambda, REST API, stage `prod` | Kiểm tra tài nguyên nào nhận tag trong CloudFormation và ghi rõ phần không gắn được | `sv1-tuan-3.md` |
| Lọc tag `Project=idp-textract` trả cả tài nguyên tuần 2 và stack `-test` | Hai stack dùng chung giá trị tag, bucket docs của `-test` có suffix riêng | Đọc `TableName`, `FunctionName` từ Outputs của stack và suy suffix từ tên stack trong cleanup | Tag chung không đủ phân biệt tài nguyên giữa các stack; tên stack và Outputs là nguồn xác định | `sv1-tuan-3.md` |
| Hai alarm CloudWatch ở `INSUFFICIENT_DATA` sau khi tạo | Chưa có datapoint cho metric Errors và Duration | Gửi một request hợp lệ qua API, kiểm tra lại cả hai alarm chuyển sang `OK` | Trạng thái alarm lúc chưa có dữ liệu không phải tín hiệu lỗi; kiểm alarm bằng request thật | `sv2-tuan-3.md`, commit `0d9cba1` |
| Log chứa sự kiện của nhiều lần xử lý khác nhau | Log group `/aws/lambda/idp-api` ghi chung sự kiện của các lần xử lý, khó theo vết một tài liệu | Lọc theo `docId` để đối chiếu các sự kiện tạo, khởi chạy Textract, polling và hoàn tất của cùng một tài liệu | Structured log có `docId` từ đầu giúp truy vết theo tài liệu | `sv2-tuan-3.md` |
| Dashboard CloudWatch chưa phản ánh hoạt động Lambda | Cần cấu hình đúng dimension `FunctionName=idp-api`, statistic và period cho từng metric | Cấu hình đúng dimension, statistic và period cho từng widget của dashboard | Metric không có đúng dimension thì widget trống hoặc sai số | `sv2-tuan-3.md` |
| Sau cleanup còn dòng `ValidationError` của stack đã xoá | Lệnh kiểm tra chạy sau khi stack `idp-test` bị xoá | Ghi nhận dòng lỗi không ảnh hưởng kết quả, tài nguyên tuần 2 còn nguyên | Đọc lỗi trong ngữ cảnh lệnh kiểm tra để không sửa nhầm thứ không hỏng | `sv1-tuan-3.md` |
| Console không hiển thị đầy đủ policy invoke của Lambda | Giao diện console không hiện hết policy | Xác minh bằng AWS CLI | Khi console không hiển thị đủ, dùng API hoặc CLI để đối chiếu cấu hình | `sv2-tuan-2.md` |

### 9.4 Benchmark tuần 4

| Lỗi gặp | Nguyên nhân | Cách xử lý | Bài học | Nguồn |
|---|---|---|---|---|
| Bản protocol đầu thiếu mode so sánh theo field và confidence FORMS | Bản nháp chưa tách `comparison_mode` cho từng field và chưa tính confidence của FORMS | Rà lại theo góp ý GVHD, viết bản chốt có mục 4 và 8 trước khi đo | Chốt định nghĩa đo và nhận góp ý trước khi chạy, vì sửa sau khi có số sẽ phải đo lại | `sv1-tuan-4.md` |
| `align_ground_truth.py` dừng vì thiếu `delivery_address` trong `CASEFOLD_FIELDS` | Field có trong ground truth nhưng chưa được khai báo mode so sánh | Thêm `delivery_address` vào danh sách rồi chạy lại; dùng `--self-check` để kiểm tra đổi chỗ field | Mỗi field cần được khai báo mode so sánh tường minh; kiểm tra bằng self-check thay vì sửa khi gặp lỗi | `sv1-tuan-4.md` |
| Lần chạy Queries đầu dừng với `KeyError: 'input_s3_key'` trong `build_raw` | Code đọc `item["input_s3_key"]`, item DynamoDB dùng khoá `s3_input_key`; job async của `employment-contract-01.pdf` đã chạy trước khi lỗi | Sửa thành `item["s3_input_key"]`, chạy lại; job async của lượt lỗi không tính vào 86 lần gọi | Đối chiếu tên khoá với item thật trước khi chạy dài; ghi rõ lần gọi đã phát sinh nhưng không đếm được | `sv1-tuan-4.md`, commit `53eff32` |
| Upload raw `lease-agreement-02.pdf` lên S3 trả `ConnectionClosedError` | Kết nối bị đóng khi tải file raw lên S3 | Tải lên tay, dòng timing để trống `raw_s3_key` | Ghi khoảng trống vào dữ liệu thay vì bỏ qua; người đọc thấy rõ file nào không có bản trên S3 | `sv1-tuan-4.md` |
| Lượt kịch bản lỗi đầu gửi 0 query nên 4 kịch bản bị misfire | `FeatureTypes = ["QUERIES"]` bắt buộc có `QueriesConfig`; request thiếu query trả `InvalidParameterException` "QueriesConfig must be used with QUERIES FeatureType." thay cho lỗi của file | Sửa `error_scenarios.py` gửi kèm 1 query hợp lệ, chạy lại; lần chạy lại trả `UnsupportedDocumentException` cho 4 kịch bản file lỗi; giữ bảng misfire 8 lượt | Kịch bản lỗi phải tách đúng lỗi cần kiểm; request sai dạng che mất lỗi của file, và lần chạy hỏng vẫn cần lưu lại | `sv1-tuan-4.md`, commit `c8876dd` |
| Lần chấm FORMS đầu dừng với exit code 2 | Kiểm tra 5 cặp đầu mỗi file thấy 16/150 cặp lệch `forms-key-map.csv`; key thật ngoài 50 nhãn (`To:`, `SERVICE AGREEMENT NO.`, `This agreement is made on`) | Đối chiếu thứ tự CHILD thấy đúng, chạy lại với `--ack-first5-warnings`; 16 cặp ghi trong `parse_warnings`, bảng nhãn giữ 50 dòng | Cảnh báo đầu file có thể là key chưa có nhãn chứ không phải lỗi ghép cặp; xác nhận thứ tự trước khi bỏ qua cảnh báo, không mở rộng bảng nhãn tuỳ tiện | `sv1-tuan-4.md` |
| Chi phí mỗi tài liệu chia cho 6 item `DONE` | Tổng chi phí Cost Explorer chia cho số item `DONE` trong bảng, chưa xác minh toàn bộ chi phí là của IDP | Báo cáo ghi rõ là chi phí trung bình theo region lọc, không phải đơn giá một lần gọi Textract | Nêu rõ tử số và mẫu số của một con số chi phí, kèm phần chưa xác minh | `sv2-tuan-4.md` |

### 9.5 Quy trình làm việc nhóm

| Lỗi gặp | Nguyên nhân | Cách xử lý | Bài học | Nguồn |
|---|---|---|---|---|
| `git pull --rebase` báo unstaged changes | Tài liệu tuần 2 còn treo chưa commit | Commit tài liệu tuần 2 trước rồi rebase | Giữ working tree sạch trước khi rebase | `sv1-tuan-3.md` |
| Các lệnh deploy trong README chưa chạy lại thật | Credential hết hạn ngày 21/12 | Ngày 24/12 lấy token mới rồi deploy stack `idp-test` bằng `aws cloudformation package` + `deploy`, tạo bucket artifact, kiểm `CREATE_COMPLETE` và đủ Outputs | Tài liệu deploy chỉ được coi là đã kiểm khi có lần chạy thật, ghi ngày chạy | `sv1-tuan-3.md` |
| Business method ban đầu dùng Mock integration, chưa phải E2E | Lần kiểm API Gateway/CORS đầu tiên chạy trên method còn dùng Mock integration | Ghi rõ lần kiểm này chưa phải E2E với backend thật; ngày 17/12 chuyển method nghiệp vụ sang Lambda Proxy rồi chạy Live E2E với tài liệu JPEG | Phân biệt smoke test kết nối với kiểm thử chức năng, tránh ghi nhận quá mức kết quả | `sv2-tuan-2.md` |

### 9.6 Bài học chung

- Nhiều lỗi chỉ lộ khi chạy thật: kiểu float của DynamoDB, `Pages` mặc định trang 1, `QueriesConfig` bắt buộc khi gửi `QUERIES`. Unit test và đọc code không thay được một lượt chạy thật có lưu raw.
- Đọc mặc định và ràng buộc của API trước khi kết luận: `Pages` của Query, tag trong CloudFormation, cách xoá object trên bucket có versioning.
- Ghi lại phần không xác minh được: `iam:GetPolicy`, Cost Allocation Tags, `PRESIGN_EXPIRES`, các lệnh README chưa chạy. Các giới hạn này giữ cho báo cáo không vượt quá bằng chứng.
- Lưu cả lần chạy hỏng: bảng misfire 8 lượt, 16 cặp `parse_warnings`, job async không đếm được, dòng `raw_s3_key` trống. Số liệu giải thích được nhờ các phần này.
- Kiểm tra trước khi bỏ qua cảnh báo: đối chiếu thứ tự CHILD trước khi dùng `--ack-first5-warnings`, và giữ bảng nhãn 50 dòng thay vì thêm nhãn theo lỗi gặp.

## 10. Đóng góp nhóm và khai báo sử dụng AI

### 10.1 Đóng góp nhóm

| Thành viên | MSV | Phần việc | Giờ theo worklog |
|---|---|---|---|
| Huỳnh Thuyên Nam (SV1) | 24110109 | Tuần 1: `docs/architecture/architecture-v1.md`, `docs/architecture/api-contract.md`, quyết định không dùng VPC. Tuần 2: backend Lambda `src/backend/` (handler, parser, test). Tuần 3: `infra/template.yaml`, deploy stack `idp-test`, cleanup, báo cáo tuần 3. Tuần 4: align ground truth, protocol benchmark, đo Queries và FORMS trên 30 mẫu, so sánh hai feature, biểu đồ, báo cáo tuần 4, lỗi gặp và bài học | Tuần 2: 10.5; tuần 3: 12.5; tuần 4: 10.0; tổng tuần 2 đến 4: 33.0 |
| Phạm Nguyễn Vương Quốc (SV2) | 24110126 | Tuần 2: frontend `src/web/`, mock API, real API transport, test Node, API Gateway trên tài khoản SV2. Tuần 3: CloudWatch dashboard, hai alarm, security review, bằng chứng w3. Tuần 4: Cost Explorer, chi phí mỗi tài liệu, Cost Allocation Tags, báo cáo bảo mật và chi phí | Tuần 2: 10.50; tuần 3: 9.5; tuần 4: chưa tổng kết |

Repo không có file worklog tuần 1 nên chưa có số giờ cho tuần 1. Worklog `docs/worklog/sv2-tuan-4.md` là bản tạm thời, cột giờ ghi "Chưa tổng kết". Hai việc demo script, recording và cleanup AWS sau demo được worklog SV2 tuần 4 ghi là chưa thực hiện.

### 10.2 Khai báo sử dụng AI

Khai báo theo từng phiên nằm ở `docs/ai-log/sv1.md` và `docs/ai-log/sv2.md`. Bảng dưới tóm tắt các dòng đã có trong hai file:

| Thành viên | Công cụ / model | Thời gian trong log | Nội dung có AI tham gia |
|---|---|---|---|
| SV1 | Codex / GPT-6 | 10/12 và 11/12/2026 | Đánh giá repo sẵn sàng triển khai; tạo `docs/reference/PROJECT-BRIEF.md`; gắn căn cứ B/G/D vào `docs/TASKS.md`; rà giới hạn ngôn ngữ Textract |
| SV1 | Claude Code (VS Code) | Từ 11/12/2026 | Tuần 1: kiến trúc, `api-contract.md`, quyết định VPC, evidence. Tuần 2: Lambda backend và hướng dẫn deploy. Tuần 3: `infra/template.yaml`, deploy và cleanup stack `idp-test`, báo cáo tuần 3. Tuần 4: log 2 dòng ngày 28/12 sửa mã commit trong báo cáo tuần 3 |
| SV2 | Antigravity - Gemini 4 Hydrogen | Từ 15/12/2026 | Frontend `src/web/`, mock API, real API transport trong `api-client.js`, test `test-api-client.js`, hướng dẫn kiểm thử PNG/JPEG và PDF |
| SV2 | ChatGPT - GPT-6 | Từ 15/12/2026 | API Gateway, CORS, kiểm thử endpoint; xác minh CloudWatch Logs, dashboard, alarm, security review; Cost Explorer và cost per document; 2 dòng ngày 29/12/2026 ở tuần 4, commit `d25105d` |

Mục 10.2 chỉ phản ánh nội dung đã ghi trong hai file log. Với SV1 tuần 4, log chỉ có 2 dòng ngày 28/12/2026 thuộc Task 1; Task 2, 3, 4, 5 không ghi vào ai-log. Trong `docs/ai-log/sv1.md` có một dòng chưa có nguyên văn prompt. Cột "Đã sửa gì, kiểm tra thế nào" trong log ghi phần kiểm tra của từng phiên; các kết quả kiểm tra của tuần 4 nằm ở mục 7 của báo cáo.

## 11. Tài liệu tham khảo

Tài liệu AWS:

- Amazon Textract, `AnalyzeDocument`: https://docs.aws.amazon.com/textract/latest/dg/API_AnalyzeDocument.html
- Amazon Textract, Querying a document (Queries): https://docs.aws.amazon.com/textract/latest/dg/querying-document.html
- Amazon Textract, Synchronous operations: https://docs.aws.amazon.com/textract/latest/dg/sync.html
- Amazon Textract, Asynchronous operations: https://docs.aws.amazon.com/textract/latest/dg/async.html
- Amazon Textract, Asynchronous processing và thông báo SNS: https://docs.aws.amazon.com/textract/latest/dg/api-async.html
- Amazon Textract, Giới hạn: https://docs.aws.amazon.com/textract/latest/dg/limits-document.html
- Amazon Textract, Ngôn ngữ hỗ trợ: https://docs.aws.amazon.com/textract/latest/dg/supported-languages.html

Tài liệu trong repo:

- `docs/TASKS.md`: kế hoạch và yêu cầu từng tuần, tiêu chí G4R, G41 đến G59, B1 đến B5.
- `docs/reference/PROJECT-BRIEF.md`: trích dẫn đề cương và rubric.
- `docs/architecture/architecture-v1.md`, `docs/architecture/api-contract.md`: kiến trúc và hợp đồng API.
- `docs/textract-notes.md`: ghi chú giới hạn và ngôn ngữ Textract.
- `docs/benchmark/protocol.md`: protocol benchmark 13 mục.
- `docs/benchmark/results-queries.md`, `docs/benchmark/results-forms.md`: báo cáo kết quả hai feature.
- `benchmark/results/queries-summary.md`, `benchmark/results/forms-summary.md`: bảng số liệu máy sinh từ CSV.
- `docs/worklog/sv1-tuan-2.md` đến `docs/worklog/sv2-tuan-4.md`, `docs/reports/sv1-tuan-2.md` đến `docs/reports/sv2-tuan-4.md`.
- `docs/ai-log/sv1.md`, `docs/ai-log/sv2.md`: nhật ký sử dụng AI.

## 12. Hướng phát triển (Phase 2 và Phase 3)

Phase 2, phân loại loại tài liệu tự động: backend hiện nhận `documentType` từ client để chọn bộ query và đường sync/async. Bước tiếp theo là tự phân loại từ nội dung tài liệu để giảm phụ thuộc vào thông tin người dùng gửi. Khi làm tự phân loại, cần gửi đủ trang cho đường async: `_queries_for` hiện chỉ gửi `Text` và `Alias`, chưa gửi `Pages`, nên raw async tuần 2 chỉ có kết quả trang 1 (`employment-contract-01.pdf` có 18 block QUERY và 13 block QUERY_RESULT). Benchmark tuần 4 đã gửi `Pages: ["*"]` nên kết quả đo chưa phản ánh trọn đường async của backend.

Phase 3, quy trình phê duyệt khi confidence thấp: backend đã có `LOW_CONFIDENCE_THRESHOLD` mặc định 80 và trả confidence cho từng field, nhưng chưa có luồng gửi người duyệt. Dữ liệu Queries tuần 4 cho thấy lọc ngưỡng 80 làm giảm coverage xuống 94.0% và vẫn để lọt 1 slot sai; FORMS chưa có slot nào dưới 80 nên chưa kiểm tra được ngưỡng. Muốn dựng Phase 3 cần thêm dữ liệu giấy tờ thật để chọn ngưỡng và cách xử lý từng field.

Hướng nghiên cứu tiếp: đo hiệu quả tự động hoá so với nhập liệu thủ công bằng người thật, thay vì chỉ so hai feature Textract. Với 30 mẫu tổng hợp, FORMS đạt 319/319 nên đáng thử như phương án thay thế hoặc bổ sung cho Queries; cần thử trên giấy tờ thật, tài liệu tiếng Việt và các loại ngoài 9 loại mẫu, kèm xử lý 120 cặp ngoài bảng nhãn và mở rộng bảng key.

Công việc hạ tầng còn lại: đưa dashboard và hai alarm CloudWatch từ console vào `infra/template.yaml` để deploy lại không mất, gắn action thông báo cho alarm; bật Cost Allocation Tags khi có quyền để tách chi phí theo tag; hoàn tất demo script, recording và cleanup AWS sau demo theo danh sách việc còn lại trong worklog SV2 tuần 4.
