# Chia việc

SV1 và SV2 là chỗ giữ tên, đổi thành tên thật một lần rồi thôi. Mỗi người tối thiểu 8 giờ mỗi tuần, cột giờ dưới đây chỉ là ước lượng, giờ thật ghi vào worklog.

Quy tắc để không conflict: mỗi bảng dưới đây thuộc về một người. Không sửa bảng của người kia. Cần đổi việc của nhau thì nhắn rồi để người đó tự sửa.

Bảng phân quyền file đầy đủ ở [ONBOARDING.md](ONBOARDING.md).

## Tuần 1 (04/12 - 11/12): khảo sát, kiến trúc, nền

### SV1, 9.5 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Đọc docs Textract Queries và AnalyzeDocument, ghi lại giới hạn số query mỗi request vào `docs/textract-notes.md` | 2 | Có ghi chú kèm link docs |
| Vẽ kiến trúc v1 bằng draw.io, export PNG vào `docs/` | 2 | Ảnh khớp với những gì sẽ deploy |
| Kiểm tra quyền LabRole và khả năng dùng SNS/SQS cho thông báo Textract async | 0.5 | Ghi lại quyền thực tế và quyết định luồng hoàn tất; không dựa vào quyền IAM giả định |
| Tạo bucket S3 chứa tài liệu, bật block public access, bật versioning | 1.5 | `aws s3api get-public-access-block` trả về 4 dòng true |
| Sinh 3 biểu mẫu đầu tiên (1 hợp đồng, 1 đơn từ, 1 PDF nhiều trang), lưu vào `samples/` | 0.5 | Làm trước tiên trong tuần, SV2 có file để chạy Textract |
| Sinh tiếp 27 biểu mẫu còn lại (hợp đồng, đơn từ), lưu vào `samples/` | 1.5 | Đủ 30 file, có cả PDF nhiều trang và ảnh scan |
| Viết bộ câu hỏi query dạng JSON theo từng loại giấy tờ | 1.5 | File `config/query-config.json` có alias và câu hỏi cho mỗi trường |

### SV2, 9 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Tạo repo Git, push lên, điền tên hai người vào README, tag `Project` và `Owner` cho tài nguyên | 1 | Repo chạy được, README có tên 2 người, có mục deploy và cleanup |
| Tạo DynamoDB table, chốt partition key `docId`, ghi thử một item bằng CLI | 2 | `aws dynamodb get-item` đọc lại được item vừa ghi |
| Tạo Lambda khung, gắn LabRole, in thử biến môi trường | 1.5 | Function chạy được từ console |
| Chạy thử AnalyzeDocument với Queries trên 2 đến 3 mẫu, lưu response JSON | 3 | Có file response trong repo, hiểu được cấu trúc block QUERY và QUERY_RESULT |

Chỉ task chạy thử Textract cần file mẫu của SV1. Tự viết 3 câu hỏi query ngay trong lần gọi thử, không chờ `config/query-config.json`. Ba task còn lại làm song song được.
| Viết worklog tuần 1 | 1.5 | Đủ 8 giờ, có bằng chứng |

## Tuần 2 (11/12 - 18/12): chức năng chính chạy được

### SV1, 10 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Triển khai luồng bất đồng bộ `StartDocumentAnalysis` → nhận thông báo hoàn tất → lấy đủ trang kết quả qua `GetDocumentAnalysis` | 3 | Xử lý được PDF nhiều trang, pagination và trạng thái thất bại; cách thông báo phù hợp quyền LabRole đã xác minh |
| Viết parser: từ block `QUERY` lấy câu trả lời ở `QUERY_RESULT`, xử lý trường hợp không có kết quả | 2.5 | Có unit test nhỏ cho parser, chạy được với response đã lưu |
| Ghi kết quả vào DynamoDB: trường đã lấy, confidence, con trỏ tới file raw JSON trên S3 | 1.5 | Item dưới 400 KB, raw JSON nằm ở prefix `raw/` |
| Xử lý lỗi: file sai định dạng, Textract trả `FAILED`, tài liệu quá lớn | 1.5 | Mỗi lỗi có log rõ ràng, không nuốt lỗi |
| Test với 3 tài liệu nhiều trang | 1.5 | Có ảnh chụp kết quả trong DynamoDB |

### SV2, 10 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Tạo API Gateway HTTP API: `POST /documents`, `GET /documents`, `GET /documents/{id}` | 2.5 | Gọi được bằng curl |
| Nối Lambda proxy integration, bật CORS đúng origin | 1.5 | Gọi từ trình duyệt không bị chặn CORS |
| Giao diện tĩnh trên S3: upload, danh sách tài liệu, trang chi tiết | 4 | Hiển thị được trường, confidence, và ảnh gốc qua presigned URL |
| Đánh dấu trực quan trường có confidence thấp, tách khỏi trường không tìm thấy | 1 | Hai trạng thái nhìn khác nhau, không lẫn |
| Ghi worklog tuần 2 | 1 | Đủ 8 giờ, có bằng chứng |

## Tuần 3 (18/12 - 25/12): tích hợp, bảo mật, monitoring, IaC

### SV1, 9 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Viết template CloudFormation hoặc SAM cho toàn bộ hệ thống | 4 | `sam deploy` hoặc `aws cloudformation deploy` tạo lại được từ đầu |
| Đưa tag `Project` và `Owner` vào template cho mọi tài nguyên | 1 | `aws resourcegroupstaggingapi get-resources` thấy đủ tag |
| Viết README: điều kiện, deploy, cleanup từng bước | 2 | Người khác làm theo được mà không hỏi |
| Viết script cleanup xoá tài nguyên theo stack | 1 | Chạy xong không còn gì tính tiền |
| Rà lại quyền của LabRole, ghi chú quyền nào thực sự cần | 1 | Giải thích được khi vấn đáp |

### SV2, 9 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| CloudWatch dashboard: số lần gọi, lỗi, thời gian chạy của Lambda | 2 | Ảnh dashboard có region và khoảng thời gian |
| Alarm khi Lambda `Errors > 0` và khi `Duration` vượt ngưỡng | 2 | Alarm chuyển sang `In alarm` khi thử lỗi cố ý |
| Log có cấu trúc: mỗi dòng có `docId`, bước đang chạy, thời gian | 1.5 | Query log theo `docId` ra được cả luồng |
| Kiểm tra bảo mật: bucket private, presigned URL hết hạn sau 5 phút, không có port mở ra ngoài | 2 | Có ảnh chụp từng mục |
| Thu thập evidence tuần 3 vào `evidence/w3/sv2/` | 1.5 | Ảnh có Account ID, region, thời gian, không crop |

## Tuần 4 (25/12 - 01/01): test, so sánh, chi phí, dọn dẹp, báo cáo

### SV1, 10 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Gán nhãn đáp án đúng cho 30 tài liệu, lưu CSV | 2.5 | Mỗi trường có giá trị kỳ vọng |
| Đo độ chính xác từng trường của Queries | 2 | Có precision, recall, confidence trung bình |
| Chạy AnalyzeDocument FORMS trên cùng bộ tài liệu để so sánh | 2 | Có bảng so sánh số trường lấy được và độ đúng |
| Viết phần Implementation và Testing của báo cáo, kèm biểu đồ | 2.5 | Số liệu khớp với file CSV |
| Viết phần lỗi gặp và bài học | 1 | Lấy từ worklog, có ít nhất 3 lỗi thật |

### SV2, 10 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Cost Explorer lọc theo tag `Project` và theo service | 1.5 | Ảnh có khoảng thời gian và bộ lọc hiển thị rõ |
| Tính chi phí mỗi tài liệu, đề xuất cách giảm | 1.5 | Có con số, có so sánh trước và sau tối ưu |
| Viết phần bảo mật và chi phí của báo cáo | 2.5 | Khớp với ảnh evidence |
| Dọn dẹp: stop/delete toàn bộ, chụp ảnh trước và sau | 1.5 | Ảnh chứng minh không còn tài nguyên tính tiền |
| Viết kịch bản demo và quay video ≤ 10 phút, cả hai cùng nói | 3 | Video có upload, kết quả, confidence thấp, dashboard |

## Cuối kỳ, cả hai

| Task | Xong khi |
|---|---|
| Rà checklist trước khi nộp trong PROJECT-NOTES.md mục 6 | Không còn ô nào chưa tick |
| Gộp AI log hai người vào form báo cáo tuần | Không còn dòng trống |
| Đọc lại toàn bộ báo cáo, mỗi người đọc phần của người kia | Giải thích được cả bài khi vấn đáp |
| Đóng gói thư mục `P<ProjectNo>_<ID1>_<ID2>` | Đủ 8 mục theo mục 6 của PROJECT-NOTES.md |
