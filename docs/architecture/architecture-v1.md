# Kiến trúc v1 (bản nháp)

File này là bản nháp để chốt thiết kế, **không phải bản nộp**. Rubric [G42](../reference/PROJECT-BRIEF.md#g42) bắt diagram dùng icon AWS chính thức và khớp đúng hệ thống đã deploy, nên phải vẽ lại bằng draw.io (bộ icon AWS Architecture) rồi export PNG/PDF. Sơ đồ Mermaid dưới đây chỉ để chốt thành phần và luồng.

## Sơ đồ

```mermaid
flowchart LR
  U["Người dùng"] --> WEB["Web tĩnh<br/>S3 bucket public đọc"]
  WEB -->|"PUT qua presigned URL"| DOCS["S3 tài liệu<br/>private, tag Project/Owner"]
  WEB -->|"GET /documents/{docId}"| API["API Gateway<br/>REST + CORS"]
  API --> LAPI["Lambda API<br/>LabRole"]
  LAPI -->|"presigned GET"| DOCS
  LAPI -->|"ghi trạng thái + kết quả"| DDB["DynamoDB<br/>partition key docId"]
  LAPI -->|"1 trang: AnalyzeDocument QUERIES"| TXS["Textract"]
  DOCS -->|"nhiều trang: StartDocumentAnalysis QUERIES"| TXA["Textract async"]
  TXA -->|"JobStatus qua NotificationChannel"| SNS["SNS topic"]
  SNS --> SQS["SQS queue"]
  SQS --> LFIN["Lambda finalize"]
  LFIN --> DDB
  LFIN -->|"response thô raw/docId"| DOCS
  TXS -->|"QUERY_RESULT ngay trong response"| LAPI
```

Hai nhánh Textract cùng ghi về DynamoDB: nhánh đồng bộ trả kết quả ngay trong lần gọi Lambda API; nhánh bất đồng bộ trả job, kết quả về sau qua thông báo. Phía UI chỉ đọc trạng thái trong DynamoDB nên không cần biết tài liệu đi nhánh nào.

## Chọn dịch vụ và lý do

| Thành phần | Vì sao chọn | Ràng buộc Lab |
|---|---|---|
| Amazon Textract Queries | Đề bài yêu cầu [B1](../reference/PROJECT-BRIEF.md#b1-products); hỏi thẳng trường cần lấy, trả về `Confidence` từng trường | Chỉ tiếng Anh, nên bộ mẫu đã chuyển sang tiếng Anh |
| S3 (2 bucket) | Chứa tài liệu gốc và response thô; web tĩnh để rẻ và không cần EC2 | Bucket tài liệu private; web chỉ đọc công khai, ghi rõ trong phần bảo mật |
| Lambda (3 function) | API, khởi tạo job, hoàn tất job; không phải quản máy | Phải dùng LabRole có sẵn; concurrency tối đa 10 |
| DynamoDB | Lưu trạng thái và trường đã trích xuất, UI đọc nhanh | Item tối đa 400 KB nên response thô để ở S3 |
| API Gateway (REST) | Cổng duy nhất cho web, bật CORS | Không giới hạn riêng ngoài quota chung của Lab |
| SNS + SQS | Nhận thông báo job xong, tránh Lambda chờ | `NotificationChannel` cần role mà `textract.amazonaws.com` assume được — **chưa xác nhận** |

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

## Chỗ còn treo: cách nhận job xong

Có hai phương án, chọn theo kết quả kiểm tra LabRole:

- **A — SNS → SQS → Lambda finalize** (sơ đồ trên). Chỉ chạy được nếu trust policy của LabRole có `textract.amazonaws.com`.
- **B — Lambda gọi `GetDocumentAnalysis` có nghỉ giữa các lần.** Không cần thêm quyền, nhưng phải tự xử lý retry và trạng thái treo.

Hạn mức Get là 50 TPS ở us-east-1, 30 tài liệu chạy tuần tự không chạm ngưỡng. Nếu chọn B thì sửa sơ đồ: bỏ SNS/SQS, thêm mũi tên từ Lambda finalize sang Textract, và ghi lý do vào báo cáo.

## Việc cần bấm trên console để chốt sơ đồ

1. **Kiểm tra LabRole.** IAM → Roles → `LabRole` → tab Trust relationships. Tìm `textract.amazonaws.com`. Có → phương án A; không có → phương án B. Chụp màn hình phần trust policy (che account ID nếu cần, nhưng giữ nguyên khung, không crop).
2. **Ghi nhận VPC mặc định.** VPC console, region `us-east-1` → Your VPCs. Chụp màn hình VPC mặc định kèm danh sách subnet để chứng minh đã xem phần mạng và cố ý không dựng thêm. Không xoá VPC mặc định.
3. **Tạo bucket tài liệu.** Tên dạng `idp-docs-<account-id>`, region `us-east-1`, bật Block all public access, tag `Project` và `Owner`. Bật versioning nếu muốn khôi phục nhầm, không bắt buộc.
4. **Tạo bucket web.** Chỉ bucket này bật static website hosting; ghi rõ trong báo cáo là bucket duy nhất public.
5. **Ghi evidence.** Mỗi ảnh phải thấy Account ID, Region và thời gian trên thanh console; lưu vào `evidence/w1/sv1/`. Không chỉnh sửa ảnh.

Sau khi có kết quả bước 1 và 2, cập nhật lại sơ đồ này rồi mới vẽ bản icon AWS.
