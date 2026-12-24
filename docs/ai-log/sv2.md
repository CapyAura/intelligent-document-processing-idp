# AI log - SV2: Phạm Nguyễn Vương Quốc (24110126)

File này của riêng bạn, không ai sửa vào. Copy nguyên bảng vào form báo cáo tuần trên portal.

- Prompt dán nguyên văn, kể cả prompt viết sai rồi sửa.
- Cột "Phần AI tạo ra" ghi ngắn: file nào, hàm nào, đoạn nào.
- Cột "Đã sửa gì" phải nói được đã kiểm tra bằng gì: chạy test, so output, xem trong console.
- Tuần nào không dùng AI thì ghi "Không dùng AI" để khỏi bỏ trống.

## Tuần 1 (04/12 - 11/12)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| | | | | | |

Cách tải và cài đặt AWS CLI phiên bản 2 trên Windows.
Code để thêm một test item vào bảng DynamoDB idp-documents để kiểm tra bảng đã hoạt động.
Code kiểm thử để ghi một item có mã TEST-LAMBDA-001 vào DynamoDB table idp-documents.
Cách sử dụng Amazon Textract Bulk Document Uploader để kiểm thử AnalyzeDocument với Queries trên 2–3 biểu mẫu mô phỏng.


## Tuần 2 (11/12 - 18/12)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| | | | | | |

Dùng Antigravity - Gemini 4 Hydrogen
Xây dựng giao diện Frontend và Mock API theo API contract v0.8, hỗ trợ upload tài liệu, xử lý đồng bộ/bất đồng bộ, polling, hiển thị kết quả và confidence.
Rà soát mã nguồn Frontend để đảm bảo đáp ứng API contract và yêu cầu SV2.
Hướng dẫn kiểm thử quy trình xử lý tài liệu PNG/JPEG và PDF đồng bộ/bất đồng bộ, xác minh các tình huống lỗi HTTP, kiểm tra giao diện Responsive và Browser Console, đồng thời rà soát cú pháp JavaScript và thông tin nhạy cảm trước khi commit.
Triển khai Real API Transport trong [api-client.js] và thêm test tại [test-api-client.js].

Dùng ChatGPT GPT 6
Hướng dẫn tạo REST API Gateway trên AWS Console, tạo ba resource bắt buộc, cấu hình các method POST/GET và OPTIONS, thiết lập CORS và triển khai stage prod.
Hướng dẫn sử dụng AWS CLI để kiểm tra REST API, API ID, resource ID, stage deployment và danh sách resource/method đã tạo.
Hướng dẫn kiểm thử CORS preflight và gửi HTTP request đến ba endpoint API Gateway bằng PowerShell/curl.exe; phân tích status code và response.
Kiểm tra cấu hình CORS ở backend, chạy unit test, đóng gói (build) gói triển khai Lambda và kiểm tra tính hợp lệ của tệp ZIP trước khi triển khai.
Triển khai gói backend đã cập nhật lên tài khoản AWS của SV2, cấu hình các biến môi trường (environment variables) cần thiết, đồng thời kiểm tra việc thực thi Lambda và các phản hồi CORS.
Cấu hình và kiểm tra các route bắt buộc của API Gateway, tích hợp Lambda Proxy, các phương thức OPTIONS MOCK, quyền gọi hàm (invocation permissions) và việc triển khai trên môi trường production (production stage).
Kết nối API Client ở frontend với API Gateway đã triển khai; triển khai các luồng tạo tài liệu, tải lên S3 bằng presigned URL, phân tích tài liệu và kiểm tra trạng thái kết quả (result polling) trong khi vẫn duy trì chế độ Mock Mode.
Kiểm thử quy trình xử lý tài liệu thực tế đi qua API Gateway, S3, Lambda, Textract và DynamoDB; xác minh các phản hồi HTTP và kết quả dữ liệu trích xuất được.

## Tuần 3 (18/12 - 25/12)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| | | | | | |

ChatGPT GPT 6
Hướng dẫn kiểm tra và xác minh CloudWatch Logs, thiết lập Dashboard giám sát Lambda (Invocations, Errors, Duration), tạo CloudWatch Alarms cho Errors và Duration, thực hiện Security Review các dịch vụ AWS hiện có, đồng thời kiểm thử và thu thập evidence đầy đủ.
Kiểm tra CloudWatch Logs và xác định các sự kiện ghi nhận trong vòng đời xử lý tài liệu.
Hướng dẫn lọc log theo docId để truy vết quá trình xử lý của một tài liệu.
Đánh giá ảnh evidence CloudWatch Logs, xác minh các bước tạo tài liệu, phân tích Textract, polling và hoàn thành xử lý.
Đối chiếu evidence hiện có với yêu cầu structured logging và xác định task đã đủ minh chứng hay chưa.
Đánh giá ảnh IAM Role và các policy được gắn, xác định mức độ minh chứng cho Least Privilege.
Kiểm tra evidence S3 về Block Public Access, Versioning và Encryption at Rest.
Hướng dẫn chụp minh chứng S3 CORS và kiểm tra cấu hình truy cập.
Hướng dẫn thu thập evidence Encryption in Transit cho API Gateway và S3 thông qua HTTPS.

## Tuần 4 (25/12 - 01/01)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| | | | | | |
