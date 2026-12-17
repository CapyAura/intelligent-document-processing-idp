# Kiến trúc v1

Bản nộp là [`architecture-v1.png`](architecture-v1.png) (nguồn: [`architecture-v1.html`](architecture-v1.html), icon lấy từ bộ AWS Architecture Icons chính thức). PNG dựng bằng trình duyệt từ HTML nhúng SVG icon, không chụp màn hình console nên không có Account ID. Không mở được draw.io trong môi trường làm việc, nhưng sơ đồ vẫn dùng đúng icon AWS Architecture và khớp hệ thống đã deploy. Sơ đồ Mermaid dưới đây giữ lại làm bản nháp để đối chiếu.

## Sơ đồ

```mermaid
flowchart LR
  U["Người dùng"] --> WEB["Web tĩnh<br/>S3 bucket public đọc"]
  WEB -->|"PUT qua presigned URL"| DOCS["S3 tài liệu<br/>private, tag Project/Owner"]
  WEB -->|"GET /documents/{docId}"| API["API Gateway<br/>REST + CORS"]
  API --> LAPI["Lambda API<br/>LabRole"]
  LAPI -->|"presigned GET, ghi response thô raw/docId"| DOCS
  LAPI -->|"ghi trạng thái + kết quả"| DDB["DynamoDB<br/>partition key docId"]
  LAPI -->|"PNG/JPEG: AnalyzeDocument QUERIES"| TXS["Textract"]
  LAPI -->|"PDF: StartDocumentAnalysis QUERIES"| TXA["Textract async"]
  LAPI -->|"mỗi GET khi ANALYZING: GetDocumentAnalysis"| TXA
  TXA -->|"JobStatus và block khi SUCCEEDED"| LAPI
  TXS -->|"QUERY_RESULT ngay trong response"| LAPI
```

Hai nhánh Textract cùng ghi về DynamoDB: nhánh đồng bộ trả kết quả ngay trong lần gọi Lambda API; nhánh bất đồng bộ trả job, kết quả được lấy trong lượt `GET /documents/{docId}` kế tiếp chứ không cần một Lambda poller riêng. Nhánh do loại file quyết định: ảnh PNG/JPEG đi đồng bộ vì luôn một trang, PDF đi bất đồng bộ; TIFF không nhận. Phía UI chỉ đọc trạng thái trong DynamoDB nên không cần biết tài liệu đi nhánh nào.

## Chọn dịch vụ và lý do

| Thành phần | Vì sao chọn | Ràng buộc Lab |
|---|---|---|
| Amazon Textract Queries | Đề bài yêu cầu [B1](../reference/PROJECT-BRIEF.md#b1-products); hỏi thẳng trường cần lấy, trả về `Confidence` từng trường | Chỉ tiếng Anh, nên bộ mẫu đã chuyển sang tiếng Anh |
| S3 (2 bucket) | Chứa tài liệu gốc và response thô; web tĩnh để rẻ và không cần EC2 | Bucket tài liệu private; web chỉ đọc công khai, ghi rõ trong phần bảo mật |
| Lambda (1 function) | Một function API xử lý cả ba route: tạo tài liệu, khởi tạo job, và hỏi lại kết quả job ngay trong lượt `GET`; không phải quản máy | Phải dùng LabRole có sẵn; concurrency tối đa 10 |
| DynamoDB | Lưu trạng thái và trường đã trích xuất, UI đọc nhanh | Item tối đa 400 KB nên response thô để ở S3 |
| API Gateway (REST) | Cổng duy nhất cho web, bật CORS | Không giới hạn riêng ngoài quota chung của Lab |
| Polling `GetDocumentAnalysis` | Nhận kết quả job async mà không cần thêm quyền nào, gọi từ lượt `GET` | Trust policy của `LabRole` không có `textract.amazonaws.com` nên `NotificationChannel` không dùng được; trần Get là 50 TPS ở us-east-1 |

## Quyết định VPC: không tạo VPC riêng

Kế hoạch tuần 1 trong đề bài [B4](../reference/PROJECT-BRIEF.md#b4-week-plan) ghi "set up the foundation (VPC/IAM LabRole/S3...)". Ngoặc đơn đó liệt kê ví dụ về phần nền, không phải danh sách bắt buộc: cùng câu đó nhắc IAM LabRole, mà Lab cấm tạo role — nghĩa là dùng cái có sẵn chứ không phải tạo mới. Với VPC cũng vậy: account Learner Lab đã có VPC mặc định ở từng region, ta ghi nhận nó và không dựng thêm cái thứ hai.

Vậy thì phần nền của đồ án gồm những gì: region `us-east-1`, LabRole, hai bucket S3 kèm tag, bảng DynamoDB kèm tag, tagging plan, và quyết định mạng. Không thiếu mục nào trong danh sách của B4 — chỉ khác ở chỗ VPC là VPC mặc định do AWS tạo sẵn.

Lý do không tạo VPC riêng và không đưa Lambda vào VPC:

- Không có EC2, không có RDS, không có tài nguyên nào cần đặt trong subnet. Lambda mặc định chạy ngoài VPC và gọi S3, DynamoDB, Textract qua endpoint công khai.
- Đưa Lambda vào VPC thì mất đường ra Internet, phải thêm NAT Gateway để gọi Textract, tốn credit và thêm một điểm hỏng lúc demo.
- VPC endpoint cho S3 và DynamoDB thì miễn phí, nhưng chỉ dùng được khi Lambda nằm trong VPC; Textract không có gateway endpoint, phải dùng interface endpoint và cái đó tính tiền theo giờ.
- Rubric [G51](../reference/PROJECT-BRIEF.md#g51) chấm diagram phải khớp hệ thống đã deploy. Vẽ VPC mà bên trong rỗng còn tệ hơn không vẽ.

Cách trả lời khi bị hỏi: "Đề cho VPC như một ví dụ về phần nền. Kiến trúc này serverless hoàn toàn, không có thành phần nào chạy trong subnet, nên nhóm dùng VPC mặc định của account và không tạo thêm; nếu đưa Lambda vào VPC thì phải thêm NAT Gateway, vừa tốn credit vừa tăng điểm hỏng mà không đổi lại được gì về bảo mật." Ghi nguyên đoạn này vào mục kiến trúc của báo cáo.

### Nếu giảng viên yêu cầu phải có VPC riêng

Đường duy nhất không phải dựng EC2: tạo VPC với subnet riêng, đưa Lambda vào, thêm gateway endpoint cho S3 và DynamoDB (miễn phí) và interface endpoint cho Textract (tính tiền theo giờ, mỗi AZ một endpoint). Không dùng NAT. Làm vậy phải xoá endpoint ngay sau buổi chạy. Chỉ làm khi được yêu cầu rõ, và hỏi trước vì phát sinh chi phí — đừng tự thêm để "cho đủ".

## Cách nhận job xong: đã chốt phương án B

Kiểm tra ngày 11/12/2026 trên account `3820-0925-6711`, region `us-east-1`: trust policy của `LabRole` liệt kê 52 service principal (dòng 9–60), **không có `textract.amazonaws.com`**. Có `sns.amazonaws.com` (dòng 13) và `sqs.amazonaws.com` (dòng 31), nhưng điều đó không cứu được phương án A: bên cần được tin là Textract chứ không phải SNS.

Hệ quả: `NotificationChannel` của `StartDocumentAnalysis` đòi một role mà `textract.amazonaws.com` assume được, mà Lab cấm tạo role. Nên A không tồn tại trong account này, chốt B:

- Lambda API gọi `StartDocumentAnalysis` không kèm `NotificationChannel`, ghi `jobId` và trạng thái `ANALYZING` vào DynamoDB trước khi trả 202.
- Không có Lambda poller riêng. Lượt `GET /documents/{docId}` khi thấy `ANALYZING` tự gọi `GetDocumentAnalysis` một lần, và phải giữ lease `lockUntil` trên DynamoDB thì mới được hỏi, để hai lượt `GET` cùng lúc không tạo hai đường hỏi trùng.
- Hai mốc thời gian, cùng đếm từ `analyzeStartedAt`: 15 phút cho lượt analyze bị ngắt (item `ANALYZING` mà thiếu kết quả lẫn `jobId`, ghi `FAILED` với `INTERRUPTED`), và 30 phút cho job Textract còn `IN_PROGRESS` (ghi `FAILED` với `TEXTRACT_TIMEOUT`).
- Bỏ luôn câu hỏi "`LabRole` có `lambda:InvokeFunction` không": không còn lời gọi `Invoke` nào trong luồng, nên không phải xác minh quyền này trong từng account.

Hạn mức Get là 50 TPS ở us-east-1, 30 tài liệu chạy tuần tự không chạm ngưỡng.

Ghi vào báo cáo phần problems and lessons: LabRole thiếu `textract.amazonaws.com`, nên thiết kế bỏ SNS/SQS chuyển sang polling; evidence là ba ảnh chụp trust policy nối dòng 1–66 trong `evidence/w1/sv1/`.

## Việc cần bấm trên console để chốt sơ đồ

1. ~~**Kiểm tra LabRole.**~~ Xong 11/12/2026. Trust relationships của `LabRole` không có `textract.amazonaws.com` → phương án B. Ảnh: `01a`–`01d` trong `evidence/w1/sv1/`, nối dòng 1–66. Không che Account ID: rubric cần thấy đúng account đã thao tác.
2. ~~**Ghi nhận VPC mặc định.**~~ Xong. VPC mặc định `vpc-0cd799900ef814a6f`, 6 subnet trải `us-east-1a`–`1f`, không dựng thêm, không xoá. Ảnh: `02-vpc-default.png`, phải chụp lại toàn màn hình.
3. ~~**Tạo bucket tài liệu.**~~ Xong. `idp-docs-382009256711`, `us-east-1`, Block all public access, versioning bật, tag `Project=idp-textract`, `Owner=nam`. Ảnh: `03-s3-docs.png`.
4. ~~**Tạo bucket web.**~~ Xong. `idp-web-382009256711`, tạo 13:57 cùng ngày, cùng hai tag. Bucket này là bucket duy nhất public; bật static website hosting khi upload trang.
5. **Ghi evidence.** Mỗi ảnh phải thấy Account ID, Region và thời gian trên thanh console, chụp toàn màn hình, lưu vào `evidence/w1/sv1/`. Không chỉnh sửa ảnh, không đặt đuôi `.png` cho file PDF.

Sơ đồ trên đã theo kết quả bước 1 và 2, vẽ được bản icon AWS.
