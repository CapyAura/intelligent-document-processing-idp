# Hợp đồng API giữa backend và web (nháp v0.10)

SV1 soạn 11/12/2026, sửa tới v0.8 cùng ngày sau sáu vòng góp ý và bản quyết định của SV2. V0.9 ngày 17/12/2026 thêm xác nhận schema sau khi handler chạy trên Lambda; v0.10 cùng ngày thêm CORS ở phía Lambda. Bản này chưa phải bản chốt: mục nào ghi "cần SV2 chốt" thì phải có ý kiến của SV2 trước khi viết code bám theo.

Vì mỗi người deploy toàn bộ stack vào account Learner Lab riêng, base URL của hai bên khác nhau. Hợp đồng này chỉ ràng buộc hình dạng request và response. Mỗi bên tự cấu hình base URL của account mình, không commit giá trị của account kia.

## Quy ước chung

- Body và response đều là JSON UTF-8, header `Content-Type: application/json`.
- Thời gian theo ISO 8601 UTC, ví dụ `2026-12-11T07:43:00Z`.
- `docId` là UUID v4 dạng chuỗi, không chứa dấu `/`, dùng được làm một phần của S3 key.
- Không có phần đăng nhập. API chỉ phục vụ demo trong Lab.
- Mọi response lỗi dùng chung một hình dạng, mô tả ở mục "Envelope lỗi".
- `documentType` là một key trong `config/query-config.json` (9 loại giấy tờ). File này đã merge vào `main` (merge commit `b44ac21`), nên clone `main` là có. Server dựa vào key này để chọn bộ query. Nhánh sync hay async thì xem mục dưới, nó do loại file quyết định chứ không do `documentType`.

## Sync hay async: do loại file quyết định

Bản v0.3 cho `documentType` khai `mode` trong config rồi vá bằng cách bắt lỗi "nhiều trang" của Textract để chuyển nhánh. Bỏ cả hai:

- Nhánh sync chỉ nhận ảnh một trang: `image/png` và `image/jpeg`. Một ảnh luôn là một trang, không có gì phải đoán.
- `application/pdf` luôn đi async. `AnalyzeDocument` chỉ đọc được PDF một trang, còn câu báo lỗi khi gặp bản nhiều trang không bảo đảm nói đúng là "nhiều trang", nên không dựa vào nó để chuyển nhánh được. Đếm trang trước khi gọi thì phải parse PDF ngay trong Lambda, thêm một thư viện chỉ để chọn nhánh, không đáng.
- `image/tiff` không nhận, trả 415 như các định dạng lạ khác. AWS có hỗ trợ TIFF ở nhánh async, nhưng bộ 30 mẫu không có file TIFF nào và mở thêm định dạng chỉ để nó nằm trong danh sách thì phải kiểm ở cả ba chỗ: upload, `HeadObject`, và bảng mã lỗi. Ba định dạng trên đã đủ cho đồ án.
- Vì vậy `mode` là thuộc tính của file, không phải của `documentType`: cùng một loại giấy tờ, bản JPG đi sync, bản PDF đi async. Bộ 30 mẫu có cả hai kiểu ở 5 loại giấy tờ, nên cả hai nhánh đều có file để chạy thử.
- Trường `mode` không còn trong `config/query-config.json` (đã xoá cùng lần merge nhánh `sv1/query-config`); server lấy `contentType` từ request. `config/check_query_config.py` cũng suy mode từ đuôi file của từng loại, chỉ gom PDF thì so với hạn mức async, có ảnh thì so với hạn mức sync.
- `POST /documents` trả `mode` tính sẵn từ `contentType` để web biết trước, nhưng web không quyết định gì từ đó: sau khi gọi `/analyze` mới là lúc đọc mã HTTP, 200 thì đọc `fields` luôn, 202 thì poll.

## Endpoint, phần bắt buộc và phần tùy chọn

| Method | Path | Bắt buộc? | Việc | Mã thành công |
|---|---|---|---|---|
| POST | `/documents` | Bắt buộc | Tạo `docId`, trả presigned URL để tải file lên | 201 |
| POST | `/documents/{docId}/analyze` | Bắt buộc | Kiểm file, bắt đầu trích xuất | 200 (sync) / 202 (async) |
| GET | `/documents/{docId}` | Bắt buộc | Trạng thái và kết quả | 200 |
| GET | `/documents/{docId}/raw` | Tùy chọn | Presigned URL của file JSON thô trên S3 | 200 |
| GET | `/documents` | Tùy chọn | Danh sách tài liệu gần nhất, có phân trang | 200 |

Ba route đầu là đủ cho luồng demo. Hai route còn lại làm sau nếu còn thời gian, đừng dựng trước.

Bước tải file lên S3 không phải route của API Gateway: browser PUT thẳng vào presigned URL, nên không có dòng nào trong bảng trên cho nó. Nhưng nó vẫn là bước bắt buộc trong luồng, và nó cần cấu hình CORS riêng ở bucket.

Stage mặc định là `/prod`. Tên stage và tên route do SV2 chốt khi dựng API Gateway; nếu khác thì sửa bảng này trước, đừng sửa code trước.

## CORS

Có ba chỗ CORS riêng biệt, dễ nhầm là một:

**API Gateway**, cho các request JSON: origin của bucket web, method `GET`, `POST`, `OPTIONS`, header `Content-Type`. `OPTIONS` trả 200 từ MOCK integration, không đẩy sang Lambda.

**Lambda**, cho response của ba route. Với Lambda Proxy Integration, API Gateway chuyển nguyên response của Lambda ra browser và không tự thêm header CORS; Gateway Responses chỉ áp cho lỗi do chính API Gateway sinh ra (chặn quyền, quá thời gian), không áp cho mã 4xx/5xx mà Lambda tự trả. Nên `_json()` trong `src/backend/handler.py` gắn `Access-Control-Allow-Origin` cho mọi response, kể cả response lỗi, lấy từ biến môi trường `ALLOWED_ORIGIN` và mặc định `*`. Mặc định `*` được vì API không dùng cookie hay credential, phần xác thực thật nằm ở presigned URL.

Đừng trỏ method `OPTIONS` sang Lambda: handler không có nhánh `OPTIONS` nên sẽ trả 404, và preflight của browser coi mã khác 2xx là hỏng, dù response có kèm header CORS. `Access-Control-Allow-Methods` và `Access-Control-Allow-Headers` cũng chỉ cần trên response `OPTIONS`, tức là ở MOCK integration; thêm chúng vào mọi response JSON của Lambda là thừa.

`ALLOWED_ORIGIN` nhận đúng một origin. Muốn vừa chạy local vừa chạy web trên S3 cùng lúc thì đổi sang danh sách ngăn bằng dấu phẩy rồi trả lại đúng `Origin` của request; chưa cần nên chưa làm.

**Bucket tài liệu**, cho request PUT của browser. Cấu hình CORS của API Gateway không áp dụng cho request này vì nó đi thẳng tới S3. Bucket cần một rule như sau:

```json
[
  {
    "AllowedOrigins": ["http://idp-web-382009256711.s3-website-us-east-1.amazonaws.com"],
    "AllowedMethods": ["PUT", "GET"],
    "AllowedHeaders": ["content-type"],
    "MaxAgeSeconds": 600
  }
]
```

Origin của S3 static website dùng `http`, không phải `https`. Đặt sai scheme thì preflight fail và browser chặn PUT, còn lỗi hiện ra chỉ là một dòng CORS trong console chứ không nói gì về scheme.

Server ký presigned URL kèm `Content-Type`, nên client phải gửi đúng giá trị trong `uploadHeaders`. Gửi khác thì S3 trả 403 `SignatureDoesNotMatch`.

## POST /documents

Request:

```json
{
  "filename": "employment-contract-03.pdf",
  "contentType": "application/pdf",
  "documentType": "employment-contract"
}
```

`filename` chỉ dùng để hiển thị và lấy phần mở rộng. S3 key do server đặt, không lấy nguyên tên file của người dùng.

Response 201:

```json
{
  "docId": "b0f6c1c2-4b9e-4f0e-9a1d-2f0e7c3b55a1",
  "documentType": "employment-contract",
  "mode": "async",
  "status": "CREATED",
  "uploadUrl": "https://idp-docs-382009256711.s3.us-east-1.amazonaws.com/uploads/b0f6c1c2-....pdf?X-Amz-Algorithm=...",
  "uploadMethod": "PUT",
  "uploadHeaders": { "Content-Type": "application/pdf" },
  "expiresIn": 900,
  "maxUploadBytes": 5242880
}
```

Web gửi file trực tiếp lên `uploadUrl` bằng `uploadMethod` và đúng header trong `uploadHeaders`. Kiểm `file.size` với `maxUploadBytes` trước khi tải để khỏi tốn một vòng gọi API; con số này do server trả nên web không hard-code.

`mode` ở response này tính từ `contentType` client khai, nên nó là dự kiến. Client khai `application/pdf` rồi tải lên ảnh thì S3 đã chặn từ bước PUT vì header ký sẵn không khớp. Nhánh thật thi hành thì `/analyze` mới biết chắc, và mã HTTP của `/analyze` là thứ web bám vào.

Giới hạn hiện tại là 5 MB mỗi file, chọn theo bộ mẫu (vài trăm KB mỗi file). Con số nằm trong config của server, không phải giới hạn của dịch vụ nào, nên muốn đổi thì sửa một chỗ.

Presigned URL sống 15 phút và cùng key nên tải lại được nhiều lần, ghi đè file cũ. Đây là lý do `/analyze` phải kiểm lại file thay vì tin vào lần upload trước.

## POST /documents/{docId}/analyze

Request: body rỗng `{}`.

Server làm theo thứ tự sau:

1. `HeadObject` key `uploads/{docId}.{ext}`. Không có object thì trả 400 `UPLOAD_NOT_FOUND`, vì client chưa tải file lên hoặc tải lỗi.
2. So `ContentType` và `ContentLength` của object với giá trị client khai ở `POST /documents` và với giới hạn 5 MB. Lệch loại file trả 415, quá cỡ trả 413.
3. Một `UpdateItem` có điều kiện: đặt `status = ANALYZING`, `analyzeStartedAt` và `etag`, đồng thời xoá `jobId`, `lockUntil`, `fields`, `pageCount` và `error` của lần chạy trước, khi trạng thái hiện tại là `CREATED`, `DONE` hoặc `FAILED`. `fields` phải rỗng ngay ở bước này chứ không đợi tới lúc ghi kết quả, vì `GET` nhận ra lượt analyze bị ngắt bằng điều kiện "chưa có kết quả lẫn `jobId`"; kết quả cũ còn nằm trong item thì phép nhận dạng đó sai. Không thoả điều kiện, tức đang `ANALYZING`, thì trả 409 `CONFLICT` và dừng.
4. Nhánh sync, chỉ với ảnh PNG/JPEG: gọi `AnalyzeDocument` kèm QUERIES, ghi kết quả, trả **200** với body giống hệt `GET /documents/{docId}`.
5. Nhánh async, với PDF: gọi `StartDocumentAnalysis` không kèm `NotificationChannel`, ghi `jobId` vào cùng item, rồi trả **202**:

```json
{
  "docId": "b0f6c1c2-4b9e-4f0e-9a1d-2f0e7c3b55a1",
  "status": "ANALYZING",
  "mode": "async"
}
```

Mỗi bước trên là một lần ghi trọn vẹn, không có chuỗi ghi nửa chừng. Lỗi ở bước 4 và bước 5 trả hai mã khác nhau, đúng như bảng mã lỗi:

- Bước 4, `AnalyzeDocument` lỗi: đặt `FAILED` với `TEXTRACT_FAILED`, trả 500 `TEXTRACT_FAILED`.
- Bước 5, `StartDocumentAnalysis` lỗi: đặt `FAILED` với `TEXTRACT_FAILED`, trả 500 `INTERNAL`.

Bước 4 hỏng là Textract đã đọc file và từ chối, nên mã nói về file. Bước 5 hỏng thì chưa có job nào để client chờ, lỗi nằm ở phía server, nên trả `INTERNAL`.

Cam kết "item đã `FAILED` nên chạy lại được" chỉ đúng khi chính lần ghi `FAILED` chạy được. Trường hợp DynamoDB là thứ hỏng thì mô tả riêng ở mục "DynamoDB ghi hỏng" cuối trang.

Còn một đường hở mà xử lý lỗi không cứu được: Lambda bị ngắt giữa bước 4 hoặc bước 5, sau khi đã ghi `ANALYZING` nhưng trước khi ghi kết quả hay `jobId` (timeout, hết bộ nhớ). Lúc đó không còn ai chạy để đặt `FAILED`, và item nằm lại ở `ANALYZING` với kết quả rỗng. Nhánh sync chết trước khi ghi `fields` rơi vào đúng trạng thái đó, y hệt nhánh async chết trước khi ghi `jobId`, nên chỉ cần một cách dọn cho cả hai. Mục dưới định nghĩa nó.

Từ v0.3 không còn ai phải gọi thêm Lambda nào trong bước 5: kết quả job do chính `GET` hỏi, mô tả ở mục dưới. Nên cũng không cần quyền `lambda:InvokeFunction` trên `LabRole`, thứ chưa kiểm chứng được trong từng account.

Vì vậy web phân biệt hai trường hợp bằng mã HTTP: 200 là xong, đọc `fields` luôn; 202 là phải gọi `GET` cho tới khi `status` là `DONE` hoặc `FAILED`.

Gọi analyze theo trạng thái hiện tại:

- `CREATED`: chạy như trên.
- `ANALYZING`: trả 409 `CONFLICT`.
- `DONE` hoặc `FAILED`: chạy lại trên object đang nằm trên S3, ghi đè kết quả cũ. Lý do là presigned URL còn hiệu lực nên người dùng có thể tải file mới vào cùng key. Mỗi lần analyze server ghi lại `ETag` của object để log còn truy được lần chạy đó đọc đúng bản file nào.

## Ai hỏi kết quả job

Bản v0.2 dựng một Lambda poller riêng rồi cho Lambda API `Invoke` nó. Bỏ hẳn. Lab cấm tạo role nên không kiểm chứng được `lambda:InvokeFunction` trong `LabRole` của từng account, còn một poller chạy nền là chỗ dễ sinh trùng lặp và dễ mắc kẹt nhất. Thay bằng cách gọn hơn: **chính `GET /documents/{docId}` hỏi kết quả**, mỗi lượt một bước.

Khi `status` là `ANALYZING`, `GET` kiểm một trường hợp trước: item chưa có kết quả và cũng thiếu `jobId`. Đây là mọi kiểu analyze bị ngắt sau khi ghi `ANALYZING` mà chưa kịp lưu gì, ở nhánh nào cũng vậy. Nếu `analyzeStartedAt` đã cũ hơn 15 phút, trần timeout của Lambda, thì không lượt analyze nào còn sống: đặt `FAILED` với `INTERRUPTED` rồi trả 200 như trạng thái thất bại bình thường, và lần analyze sau chạy lại được. Dưới 15 phút thì trả nguyên `ANALYZING`, vì lượt kia có thể đang chạy thật.

Còn `jobId` thì đi tiếp ba bước:

1. Xin lease bằng một `UpdateItem` điều kiện: chỉ đặt `lockUntil = now + 60 giây` khi `lockUntil` chưa có hoặc đã nhỏ hơn `now`. Không xin được lease nghĩa là một lượt `GET` khác đang hỏi; trả ngay trạng thái hiện tại, không gọi Textract.
2. Gọi `GetDocumentAnalysis` một lần. `IN_PROGRESS` thì trả trạng thái hiện tại. `SUCCEEDED` thì lấy hết block qua `NextToken`, ghi response thô lên S3 `raw/{docId}.json`, ghi `fields`, `pageCount` và `DONE` vào DynamoDB. `FAILED` thì ghi `FAILED` kèm `TEXTRACT_FAILED`.
3. Xoá lease khi xong. Nếu Lambda chết giữa đường thì lease tự hết hạn sau 60 giây, lượt `GET` sau tiếp tục được, không cần ai dọn.

Nhịp poll do web quyết định: gọi `GET` mỗi 2 đến 3 giây. Mỗi lượt là một lời gọi `GetDocumentAnalysis`, cách xa hạn 50 TPS ở us-east-1.

Có hai mốc thời gian, mỗi mốc cho một loại kẹt khác nhau, đừng lẫn:

- **15 phút, không có jobId:** phục hồi lượt analyze bị ngắt, đặt `INTERRUPTED`. Mốc này lấy từ trần timeout của Lambda nên không cần con số riêng.
- **30 phút, có jobId mà Textract vẫn `IN_PROGRESS`:** đặt `TEXTRACT_TIMEOUT`. Mốc này không bị trần 15 phút của Lambda ràng buộc vì không Lambda nào ngồi chờ job; mỗi lượt `GET` chỉ gọi Textract một lần.

Cả hai đều đếm từ `analyzeStartedAt` và không kèm "số lần thử" nào, nên không có chuyện hai chỗ ghi hai con số lệch nhau.

Đánh đổi: không ai mở trang thì không ai hỏi, còn job Textract vẫn chạy và AWS giữ kết quả 7 ngày, mở lại trang là lấy được. Với demo thì đúng ý: không người xem thì không cần kết quả.

Không dùng SNS, SQS hay EventBridge: trust policy của `LabRole` không có `textract.amazonaws.com`, nên không có đường nào để Textract tự báo khi job xong.

## GET /documents/{docId}

Trả 200 cho mọi trạng thái đọc được, kể cả `FAILED`. Trạng thái thất bại của job không phải lỗi của request, nên không dùng mã 4xx hay 5xx.

`GET` là endpoint có tác dụng phụ khi tài liệu đang `ANALYZING`: nó hỏi Textract và có thể chuyển trạng thái sang `DONE` hoặc `FAILED`, như mô tả ở mục trên. Ngoài trường hợp đó, `GET` chỉ đọc.

Khi xong:

```json
{
  "docId": "b0f6c1c2-4b9e-4f0e-9a1d-2f0e7c3b55a1",
  "documentType": "service-contract",
  "mode": "sync",
  "status": "DONE",
  "createdAt": "2026-12-11T07:40:12Z",
  "updatedAt": "2026-12-11T07:40:19Z",
  "pageCount": 1,
  "lowConfidenceThreshold": 80,
  "fields": {
    "party_a_company_name": { "value": "ABC Services Co., Ltd.", "confidence": 98.7 },
    "total_contract_value": { "value": null, "confidence": null }
  },
  "error": null
}
```

Khi đang chạy, `fields` và `error` là `null`, `pageCount` chưa có; cả ba chỉ xuất hiện lại khi lần chạy đó xong. Khi `FAILED`:

```json
{
  "docId": "b0f6c1c2-4b9e-4f0e-9a1d-2f0e7c3b55a1",
  "documentType": "employment-contract",
  "mode": "async",
  "status": "FAILED",
  "createdAt": "2026-12-11T07:40:12Z",
  "updatedAt": "2026-12-11T07:41:02Z",
  "pageCount": 3,
  "lowConfidenceThreshold": 80,
  "fields": null,
  "error": { "code": "TEXTRACT_FAILED", "message": "Textract không đọc được tài liệu" }
}
```

Quy ước cho `fields`:

- Key là `alias` trong `config/query-config.json` của đúng `documentType` đó. Hai loại giấy tờ có thể dùng chung tên alias, không sao, vì `documentType` đã nằm trong response.
- `value: null, confidence: null` nghĩa là Textract không tìm thấy câu trả lời.
- `confidence: 0` chỉ xuất hiện khi Textract có trả về nhưng không chắc. Hai trường hợp này khác nhau, web hiển thị khác nhau: "không tìm thấy" và "độ tin cậy 0%".
- `lowConfidenceThreshold` là ngưỡng do server trả về, mặc định 80. Web tô cảnh báo khi `confidence` nhỏ hơn ngưỡng này và không tự hard-code con số.
- `confidence` là số thực 0 đến 100, đúng như Textract trả, không chia 100.

## GET /documents

Tùy chọn. Query: `limit` mặc định 20, tối đa 100; `nextToken` lấy từ response trước.

```json
{
  "items": [
    {
      "docId": "b0f6c1c2-4b9e-4f0e-9a1d-2f0e7c3b55a1",
      "filename": "employment-contract-03.pdf",
      "documentType": "employment-contract",
      "mode": "async",
      "status": "DONE",
      "createdAt": "2026-12-11T07:40:12Z"
    }
  ],
  "nextToken": null
}
```

## GET /documents/{docId}/raw

Tùy chọn. Response 200:

```json
{
  "docId": "b0f6c1c2-4b9e-4f0e-9a1d-2f0e7c3b55a1",
  "rawUrl": "https://idp-docs-382009256711.s3.us-east-1.amazonaws.com/raw/b0f6c1c2-....json?X-Amz-Algorithm=...",
  "expiresIn": 900
}
```

Response thô của Textract để ở S3 vì item DynamoDB tối đa 400 KB. Endpoint này dùng lúc demo khi cần mở block `QUERY` gốc.

## Trạng thái

`CREATED` → `ANALYZING` → `DONE` hoặc `FAILED`.

Không có trạng thái `UPLOADED`: server không biết client đã tải file xong hay chưa, vì không dùng S3 event. Trạng thái `CREATED` nghĩa là đã cấp URL, chưa chắc file đã nằm trên S3.

`FAILED` có ba mã trong `error`: `TEXTRACT_FAILED` khi Textract báo lỗi, `TEXTRACT_TIMEOUT` khi quá 30 phút kể từ `analyzeStartedAt` mà job vẫn `IN_PROGRESS`, và `INTERRUPTED` khi item ở `ANALYZING` quá 15 phút mà vẫn chưa có kết quả lẫn `jobId`, tức lượt analyze bị ngắt giữa chừng ở nhánh nào cũng vậy. Cả ba đều đọc được bằng `GET` với mã 200; analyze lại là cách thoát.

`mode` trong `GET` là nhánh đã chạy thật. Theo quy tắc chia nhánh theo loại file, nó luôn khớp `mode` trả lúc tạo; giữ trường này để web hiển thị và đối chiếu log.

## Envelope lỗi

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Không tìm thấy tài liệu"
  }
}
```

| Mã HTTP | `code` | Khi nào |
|---|---|---|
| 400 | `BAD_REQUEST` | Thiếu trường, `documentType` lạ |
| 400 | `UPLOAD_NOT_FOUND` | `/analyze` không thấy object trên S3 |
| 404 | `NOT_FOUND` | `docId` không có trong bảng |
| 409 | `CONFLICT` | Gọi analyze khi đang `ANALYZING` |
| 413 | `FILE_TOO_LARGE` | `HeadObject` thấy file vượt 5 MB |
| 415 | `UNSUPPORTED_TYPE` | File không phải PDF, PNG hay JPEG |
| 429 | `THROTTLED` | Chạm giới hạn đồng thời của Lambda trong Lab (10) |
| 500 | `INTERNAL` | Lỗi khi khởi tạo job Textract ở nhánh async, hoặc khi ghi DynamoDB. Nếu lần ghi trạng thái chạy được thì item đã `FAILED` và analyze lại được ngay; nếu chính DynamoDB hỏng thì không cam kết gì, xem mục "DynamoDB ghi hỏng" |
| 500 | `TEXTRACT_FAILED` | Textract báo lỗi ngay trong request đồng bộ |

Mã 413 không đến từ API Gateway: file không đi qua API Gateway. Nó do Lambda sinh ra khi `HeadObject` cho thấy file quá cỡ.

Mã 500 `TEXTRACT_FAILED` chỉ dùng cho nhánh sync, khi lỗi xảy ra ngay trong request. Job async chạy xong mà thất bại thì `GET` vẫn trả 200 với `status: FAILED`, không phải 500.

### DynamoDB ghi hỏng

Khi chính DynamoDB là thứ hỏng, không lần ghi nào đi qua, item nằm nguyên ở trạng thái trước đó và không ai đặt `FAILED` thay. Không thêm cơ chế riêng cho trường hợp này vì hai trạng thái còn lại đều tự thoát: item vẫn `CREATED` thì analyze lại chạy ngay; item đã sang `ANALYZING` mà thiếu kết quả lẫn `jobId` thì đồng hồ 15 phút trong `GET` dọn thành `INTERRUPTED`. Client thấy 5xx thì gọi lại analyze, và trong khoảng 15 phút đó có thể nhận 409 thay vì được chạy lại.

`message` là câu tiếng Việt hiển thị được cho người dùng. Chi tiết kỹ thuật ghi vào CloudWatch, mỗi dòng log có `docId` và bước đang chạy.

## Phần cần SV2 chốt

SV2 đã chốt cả bốn mục trong `SV2-DECISIONS.md` (11/12/2026). Ghi lại ở đây để hai bên code theo cùng một bản:

1. Tên stage và cách đặt route: stage `prod`, base path `/prod`, resource cha/con bình thường. Bảng endpoint ở trên giữ nguyên.
2. Schema item DynamoDB: bảng `idp-documents`, partition key `docId` (UUID v4). Item có `jobId`, `lockUntil`, `analyzeStartedAt`, `etag` làm trường nội bộ, không trả ra API; phần API trả ra vẫn theo file này. Nếu backend cần thêm thuộc tính nội bộ thì báo trước khi đổi.
3. CORS ở cả hai nơi: API Gateway và bucket tài liệu, theo đúng mục "CORS" ở trên.
4. Cách web đọc base URL: commit `src/web/config.sample.js` với giá trị giả, để `src/web/config.js` chứa giá trị thật của account mình và thêm nó vào `.gitignore`. Mỗi account một giá trị, không commit giá trị của người kia.

SV1 đã đối chiếu `src/backend/handler.py` với schema mục 3 trong `SV2-DECISIONS.md` ngày 17/12/2026. Handler ghi đủ các thuộc tính ở mục 3 trừ `s3Bucket`: tên bucket nằm trong biến môi trường `DOCS_BUCKET`, không lưu theo từng item. `lowConfidenceThreshold` trong response tính từ biến môi trường, không lưu trong item. Ngoài bốn trường nội bộ kể trên không có thuộc tính nào khác.

Đường dẫn web config đã là `src/web/` từ v0.8, mục 4 ở trên khớp `SV2-DECISIONS.md` mục 5.

Muốn đổi lại một trong bốn mục này thì sửa file này trước, rồi báo người kia.

## Kế hoạch mock hai bên

SV2 dựng web trước với một Lambda giả trong account của mình, trả đúng hình dạng trên, kể cả việc sync trả 200 còn async trả 202. Mock trả sai mã HTTP thì phần logic poll của web sẽ viết sai và phải sửa lại lúc tích hợp. Khi SV1 đẩy Lambda thật lên repo, SV2 pull về, deploy vào account mình bằng template sẵn có, thay mock, rồi chạy lại luồng.

## Ai sửa file này

Cả hai đọc trước khi code phần của mình. Bên nào muốn đổi phần mình phụ trách thì sửa file này trong cùng lần với code, báo người kia biết. Đổi tên trường hay thêm trạng thái mà không sửa file thì bên kia sẽ hiểu sai, và đó là loại lỗi khó tìm nhất khi hai người không dùng chung account.

Lịch sử phiên bản:

| Phiên bản | Ngày | Nội dung |
|---|---|---|
| v0.1 | 11/12/2026 | SV1 đề xuất bản đầu, chưa có ý kiến SV2 |
| v0.2 | 11/12/2026 | Sửa theo góp ý 5 điểm: thêm CORS cho bucket S3; bỏ giả định file đi qua API Gateway nên 413 do `HeadObject` sinh ra, thêm `UPLOAD_NOT_FOUND` và `UNSUPPORTED_TYPE`; chốt ai gọi poller và điều kiện được trả 202; sync trả 200 thay vì 202; tách route bắt buộc khỏi route tùy chọn; thêm `maxUploadBytes` và `web/config.sample.js` |
| v0.3 | 11/12/2026 | Sửa theo góp ý vòng 2: `mode` tách thành kế hoạch (config) và thực tế (nhánh đã chạy, server tự chuyển sync sang async khi file nhiều trang); bỏ Lambda poller, `GET` tự hỏi `GetDocumentAnalysis` với lease `lockUntil` trên DynamoDB, nên không cần quyền `lambda:InvokeFunction`; thay mốc 2 giây × 40 lần bằng hạn chót 30 phút tính từ `analyzeStartedAt`; ghi trạng thái bằng một `UpdateItem` có điều kiện nên không kẹt ở `ANALYZING` |
| v0.4 | 11/12/2026 | Sửa theo góp ý vòng 3: bỏ `mode` theo `documentType` và bỏ đường đoán "nhiều trang" từ lỗi Textract; sync chỉ nhận PNG/JPEG, PDF/TIFF luôn async; thêm `INTERRUPTED` cho `ANALYZING` quá 15 phút mà thiếu `jobId`; ghi rõ `config/query-config.json` nằm trên nhánh `sv1/query-config` chưa merge vào `main`; nói rõ web dựa vào mã 200/202 của `/analyze`, `mode` lúc tạo chỉ là dự kiến |
| v0.5 | 11/12/2026 | Sửa theo góp ý vòng 4: bỏ TIFF khỏi danh sách định dạng được nhận, trả 415, cho khớp bảng mã lỗi; `INTERRUPTED` mô tả thành phục hồi chung cho lượt analyze bị ngắt ở cả nhánh sync lẫn async; tách "hạn chót" thành hai mốc 15 phút và 30 phút, mỗi mốc một loại kẹt |
| v0.6 | 11/12/2026 | Sửa theo góp ý vòng 5: tách mã lỗi bước 4 và bước 5 (`TEXTRACT_FAILED` cho `AnalyzeDocument`, `INTERNAL` cho `StartDocumentAnalysis`) khớp với bảng mã lỗi; giới hạn cam kết "item đã `FAILED` nên chạy lại được" cho trường hợp lần ghi trạng thái chạy được; thêm mục "DynamoDB ghi hỏng" mô tả trường hợp chính DynamoDB hỏng |
| v0.7 | 11/12/2026 | Sửa theo góp ý vòng 6: bước 3 khi bắt đầu lượt analyze mới xoá luôn `fields`, `pageCount`, `error` của lần trước, không chỉ `jobId` với `lockUntil`, để phục hồi `INTERRUPTED` dựa vào điều kiện "chưa có kết quả lẫn `jobId`" vẫn đúng khi chạy lại từ `DONE` hoặc `FAILED`; nói rõ ba thuộc tính đó là `null`/chưa có suốt lúc `ANALYZING` |
| v0.8 | 11/12/2026 | Ghi nhận quyết định của SV2 trong `SV2-DECISIONS.md`: stage `prod`, schema item `idp-documents`, CORS hai nơi, web config đặt ở `src/web/`; sửa đường dẫn `web/` thành `src/web/` và câu "ba trường đầu là nội bộ" thành "cả bốn trường này" |
| v0.9 | 17/12/2026 | Ghi xác nhận của SV1 sau khi đối chiếu `src/backend/handler.py` với schema mục 3 `SV2-DECISIONS.md`: đủ thuộc tính trừ `s3Bucket` (bucket lấy từ biến môi trường `DOCS_BUCKET`), đường dẫn web config khớp từ v0.8 |
| v0.10 | 17/12/2026 | Thêm chỗ CORS thứ ba: Lambda trả `Access-Control-Allow-Origin` cho mọi response vì Proxy Integration không tự thêm header, origin lấy từ biến môi trường `ALLOWED_ORIGIN` mặc định `*`; ghi rõ `OPTIONS` phải giữ ở MOCK integration và hai header Allow-Methods/Allow-Headers không đặt trong Lambda |
