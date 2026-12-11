# Quyết định triển khai của SV2

> **Tài liệu quyết định phía SV2**  
> Căn cứ: `docs/architecture/api-contract.md` v0.7, `docs/TASKS.md`, `docs/ONBOARDING.md` và `config/query-config.json` trên nhánh `main`.  
> Trạng thái: các lựa chọn triển khai phía SV2 được ghi lại để thống nhất với SV1 trước khi tích hợp. Những phần ảnh hưởng đến cấu trúc dữ liệu backend cần SV1 xác nhận mapping.

---

## 1. Phạm vi và nguyên tắc

- SV2 phụ trách `src/web/`, API Gateway, tích hợp API với Lambda, CORS và giao diện web theo phân công trong `docs/ONBOARDING.md` và `docs/TASKS.md`.
- Mỗi sinh viên triển khai stack trong AWS Learner Lab account riêng. Base URL và cấu hình môi trường của mỗi account không dùng chung và không commit giá trị thật của người còn lại.
- API phải tuân theo hình dạng request/response và quy tắc xử lý trong `docs/architecture/api-contract.md` v0.7.
- Dùng `config/query-config.json` đã có trên `main`; SV2 không tạo bản query config riêng và không tự định nghĩa lại alias.
- Trước khi backend thật sẵn sàng, SV2 có thể làm giao diện với mock API/Lambda, nhưng mock phải mô phỏng đúng response body và HTTP status trong hợp đồng.

## 2. API Gateway: stage và routes

### Quyết định

Giữ stage mặc định **`prod`**, base path triển khai là **`/prod`**. Giữ nguyên ba route bắt buộc trong hợp đồng:

| Method | Path | Mục đích | Thành công |
|---|---|---|---|
| `POST` | `/documents` | Tạo `docId`, trả presigned URL và thông tin upload | `201` |
| `POST` | `/documents/{docId}/analyze` | Kiểm tra file và bắt đầu phân tích | `200` sync / `202` async |
| `GET` | `/documents/{docId}` | Lấy trạng thái và kết quả; có thể tiến triển job async | `200` |

Chưa triển khai hai route tùy chọn trong giai đoạn đầu:

- `GET /documents`
- `GET /documents/{docId}/raw`

### Cấu trúc resource

Tạo resource theo quan hệ cha/con của API Gateway:

```text
/
└── documents
    └── {docId}
        └── analyze
```

Không tạo một resource literal chứa nguyên chuỗi `{docId}/analyze`.

### Luồng upload

Upload file **không đi qua API Gateway**:

1. Web gọi `POST /documents`.
2. Web nhận `uploadUrl`, `uploadMethod`, `uploadHeaders`, `maxUploadBytes`.
3. Web kiểm tra kích thước file theo `maxUploadBytes`.
4. Browser PUT trực tiếp file lên S3 bằng đúng URL, method và header server trả về.
5. Web gọi `POST /documents/{docId}/analyze`.

Web không tự tạo hoặc tự ký presigned URL.

### Quy tắc xử lý sync/async

- `image/png` và `image/jpeg`: nhánh sync.
- `application/pdf`: nhánh async.
- `image/tiff` và định dạng khác: không hỗ trợ, backend trả `415`.
- `mode` được server suy ra từ `contentType`; không lấy từ `documentType` và không thêm trường `mode` vào query config.
- Web không quyết định hoàn tất chỉ dựa vào `mode` trả từ bước tạo tài liệu. Web dựa vào HTTP status của `/analyze`:
  - `200`: đọc kết quả ngay trong response.
  - `202`: tiếp tục gọi `GET /documents/{docId}` để poll đến khi trạng thái `DONE` hoặc `FAILED`.
- `409 CONFLICT`: tài liệu đang được phân tích; giao diện thông báo phù hợp, không gửi lặp analyze liên tục.

## 3. Schema item DynamoDB

### Quyết định khóa

Tiếp tục sử dụng bảng hiện có **`idp-documents`** với:

| Key | Kiểu | Giá trị |
|---|---|---|
| Partition key | String | `docId` |

`docId` là UUID v4 dạng chuỗi theo hợp đồng API.

Không tạo lại bảng chỉ để thêm các thuộc tính không phải khóa. DynamoDB cho phép lưu các thuộc tính item linh hoạt; không cần khai báo trước toàn bộ thuộc tính này trong Key schema.

### Hình dạng item đề xuất

| Thuộc tính | Kiểu DynamoDB | Ý nghĩa / thời điểm sử dụng |
|---|---|---|
| `docId` | String | Partition key; UUID v4 |
| `filename` | String | Tên file hiển thị |
| `contentType` | String | MIME type client khai báo và backend kiểm tra với S3 |
| `documentType` | String | Một trong các key của `config/query-config.json` |
| `mode` | String | `sync` hoặc `async`, suy ra từ `contentType` |
| `status` | String | `CREATED`, `ANALYZING`, `DONE` hoặc `FAILED` |
| `createdAt` | String | Thời điểm tạo, ISO 8601 UTC |
| `updatedAt` | String | Thời điểm cập nhật, ISO 8601 UTC |
| `s3Bucket` | String | Bucket lưu tài liệu |
| `s3Key` | String | Key object upload trên S3 |
| `analyzeStartedAt` | String | Thời điểm bắt đầu lượt phân tích |
| `etag` | String | ETag object S3 được dùng cho lượt phân tích |
| `jobId` | String | Textract async JobId; chỉ có ở nhánh async sau khi khởi tạo job |
| `lockUntil` | Number | Lease timestamp dùng khi GET xử lý job async |
| `fields` | Map | Kết quả theo alias của query config; mỗi field có `value` và `confidence` |
| `pageCount` | Number | Số trang khi đã có kết quả |
| `error` | Map | Lỗi xử lý, gồm `code` và `message`; null/không có khi không lỗi |

**Ghi chú schema:**

- Các thuộc tính ngoài `docId` không phải Key schema của bảng.
- `jobId`, `lockUntil`, `analyzeStartedAt` và `etag` là dữ liệu nội bộ; không trả các trường nội bộ này trong API response.
- Khi bắt đầu lượt analyze mới, backend đặt `status = ANALYZING`, cập nhật `analyzeStartedAt` và `etag`, đồng thời xóa dữ liệu lần chạy trước gồm `jobId`, `lockUntil`, `fields`, `pageCount`, `error` theo hợp đồng.
- Trong lúc `ANALYZING`, `fields` và `error` là null; `pageCount` chưa có. `jobId` có sau khi khởi tạo Textract async.
- `fields` dùng alias chính xác trong `config/query-config.json` ứng với `documentType`. Mỗi value có dạng:

```json
{
  "value": "ABC Services Co., Ltd.",
  "confidence": 98.7
}
```

- Không tìm thấy câu trả lời: `value = null`, `confidence = null`.
- `confidence = 0` là một kết quả có confidence bằng 0, không đồng nghĩa với không tìm thấy.
- `lowConfidenceThreshold` mặc định là `80` và được backend trả trong API response. Đây là cấu hình response; không bắt buộc lưu thành thuộc tính item DynamoDB.
- Không tạo GSI trong giai đoạn đầu vì route danh sách tài liệu là tùy chọn, chưa triển khai.

### Trách nhiệm tích hợp

SV2 chốt hình dạng item để hai bên dùng chung. SV1 cần map dữ liệu từ Lambda/pipeline vào schema này. Nếu backend cần lưu thêm thuộc tính nội bộ, SV1 và SV2 thống nhất trước khi thay đổi hợp đồng/schema.

## 4. CORS

Cấu hình CORS ở **hai nơi riêng biệt**. CORS của API Gateway không thay thế CORS của bucket S3.

### API Gateway

| Cấu hình | Giá trị |
|---|---|
| Allowed origin | Origin website frontend đang triển khai |
| Allowed methods | `GET`, `POST`, `OPTIONS` |
| Allowed headers | `Content-Type` |
| OPTIONS | MOCK integration, trả HTTP `200` |

Khi phát triển local, có thể thêm origin local cần thiết vào cấu hình môi trường phát triển; không bỏ origin website triển khai.

### Bucket S3 chứa tài liệu

| Cấu hình | Giá trị |
|---|---|
| Allowed origin | Origin website frontend đang triển khai |
| Allowed methods | `PUT`, `GET` |
| Allowed headers | `content-type` |
| Max age | `600` giây |

Lưu ý:

- Origin của S3 static website endpoint dùng `http` theo ví dụ trong hợp đồng; phải dùng đúng scheme và hostname thực tế.
- Presigned URL được ký kèm `Content-Type`. Browser phải gửi đúng giá trị trong `uploadHeaders`; không tự đổi header.
- Kiểm tra upload từ trình duyệt thực tế, không chỉ kiểm tra bằng `curl`.

## 5. Web config và vị trí source

Theo `docs/ONBOARDING.md`, thư mục được giao cho SV2 là `src/web/`. Vì vậy, SV2 chọn đặt cấu hình web tại:

```text
src/
└── web/
    ├── config.sample.js
    ├── config.js
    ├── index.html
    ├── app.js
    └── style.css
```

Quy tắc:

- Commit `src/web/config.sample.js` với giá trị mẫu/giả.
- `src/web/config.js` chứa Base URL thật của API trong account hiện tại.
- Thêm `src/web/config.js` vào `.gitignore`.
- Không commit URL hoặc cấu hình riêng của account người còn lại.
- **Cần SV1 cập nhật đường dẫn trong `docs/architecture/api-contract.md`** từ `web/config.sample.js` / `web/config.js` sang `src/web/config.sample.js` / `src/web/config.js`, để hợp đồng thống nhất với phân công thư mục trong `ONBOARDING.md`.

## 6. Sử dụng query config và hiển thị kết quả

- Dùng trực tiếp `config/query-config.json` trên `main`.
- `documentType` gửi lên API phải là một key hợp lệ trong `document_types`.
- Không thêm `mode` vào query config; sync/async do MIME type quyết định.
- Alias hiển thị trong web phải khớp chính xác alias của query config cho `documentType`.
- Confidence là số từ `0` đến `100`; không chia cho 100.
- Dùng `lowConfidenceThreshold` server trả về; mặc định hiện tại là `80`. Không hard-code threshold độc lập trong UI.
- Phân biệt:
  - `value: null` và `confidence: null`: không tìm thấy câu trả lời.
  - `confidence < lowConfidenceThreshold`: có kết quả nhưng cần cảnh báo confidence thấp.
  - `confidence = 0`: có kết quả với confidence 0%, không phải trạng thái không tìm thấy.

## 7. HTTP status và xử lý lỗi phía web

| HTTP | Error code / tình huống | Hành vi UI đề xuất |
|---|---|---|
| `201` | Tạo tài liệu thành công | Lưu `docId`, thực hiện PUT lên S3 |
| `200` | Analyze sync hoàn tất hoặc GET trạng thái | Hiển thị trạng thái/kết quả |
| `202` | Analyze async đã khởi tạo | Poll GET trạng thái |
| `400` | `BAD_REQUEST` / `UPLOAD_NOT_FOUND` | Hiển thị lỗi request hoặc yêu cầu upload lại |
| `404` | `NOT_FOUND` | Thông báo không tìm thấy tài liệu |
| `409` | `CONFLICT` | Thông báo tài liệu đang được xử lý |
| `413` | `FILE_TOO_LARGE` | Thông báo file vượt giới hạn |
| `415` | `UNSUPPORTED_TYPE` | Thông báo định dạng không hỗ trợ |
| `429` | `THROTTLED` | Thông báo quá tải và cho phép thử lại sau |
| `500` | `INTERNAL` / `TEXTRACT_FAILED` | Hiển thị message tiếng Việt từ error envelope |

Mọi response lỗi dùng envelope theo hợp đồng:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Không tìm thấy tài liệu"
  }
}
```

Đối với job async đã chạy xong nhưng thất bại, GET vẫn trả HTTP `200` với `status = FAILED`; web đọc `error` trong response, không coi đó là lỗi HTTP của request.

## 8. Kế hoạch mock và tích hợp

1. Dựng mock cho ba route bắt buộc.
2. Mock phải trả đúng response body và status:
   - `POST /documents`: `201`.
   - `POST /documents/{docId}/analyze`: `200` cho sync, `202` cho async.
   - `GET /documents/{docId}`: `200`, mô phỏng trạng thái `ANALYZING`, `DONE`, `FAILED`.
3. Làm UI theo luồng: khởi tạo tài liệu → PUT S3 → analyze → hiển thị kết quả hoặc poll GET.
4. Khi Lambda thật của SV1 sẵn sàng, pull code mới, deploy vào account SV2 theo template/quy trình của nhóm, thay mock bằng backend thật và kiểm thử lại.
5. Kiểm tra cả luồng ảnh sync và PDF async; kiểm tra lỗi upload, confidence thấp và không tìm thấy kết quả.

## 9. Những việc SV2 cần xác nhận với SV1

| Nội dung | Trạng thái |
|---|---|
| Giữ stage `prod` và ba route bắt buộc | Quyết định SV2; thông báo SV1 để thống nhất |
| Schema item DynamoDB ở mục 3 | SV2 đề xuất; SV1 xác nhận backend map đúng |
| Cập nhật đường dẫn web config sang `src/web/` trong API contract | Cần SV1 cập nhật vì `docs/architecture/` thuộc SV1 |
| CORS origin thực tế của website và bucket | Chốt khi có endpoint triển khai |
| Log format có `docId`, bước xử lý và thời gian | SV2 cần thống nhất với SV1 trước khi làm truy vết/dashboard |

## 10. Checklist SV2

- [ ] Gửi SV1 schema DynamoDB để xác nhận mapping.
- [ ] Thông báo giữ stage `prod` và ba route bắt buộc.
- [ ] Nhờ SV1 cập nhật đường dẫn web config trong API contract thành `src/web/`.
- [ ] Tạo mock đúng ba route và HTTP status.
- [ ] Xây dựng giao diện trong `src/web/`.
- [ ] Cấu hình Base URL riêng trong `src/web/config.js`; không commit file này.
- [ ] Cấu hình và kiểm thử CORS API Gateway.
- [ ] Cấu hình và kiểm thử CORS bucket S3 bằng trình duyệt.
- [ ] Kiểm thử upload PUT bằng đúng `Content-Type` đã ký.
- [ ] Kiểm thử sync 200, async 202, poll GET và các trạng thái confidence.
- [ ] Ghi worklog/evidence của SV2 theo tuần.

---

**Lưu ý về trạng thái quyết định:** Tài liệu này ghi lại lựa chọn triển khai phía SV2 dựa trên hợp đồng v0.7. Nó không tự thay thế `docs/architecture/api-contract.md`. Mọi thay đổi hợp đồng chung cần được cập nhật trong file hợp đồng bởi người sở hữu file và thông báo cho cả hai thành viên.
