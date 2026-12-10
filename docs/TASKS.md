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
| Sinh 3 biểu mẫu đầu tiên (1 hợp đồng, 1 đơn từ, 1 PDF nhiều trang), lưu vào `samples/` | 0.5 | Xong rồi: 3 file và `samples/ground-truth.csv` đã có, sinh lại bằng `python samples/make_samples.py` |
| Sinh tiếp 27 biểu mẫu còn lại (hợp đồng, đơn từ), lưu vào `samples/` | 1.5 | Đủ 30 file, có cả PDF nhiều trang và ảnh scan |
| Viết bộ câu hỏi query dạng JSON theo từng loại giấy tờ | 1.5 | File `config/query-config.json` có alias và câu hỏi cho mỗi trường |

### SV2, 9 giờ

| Task | Giờ | Xong khi |
|---|---|---|
| Tạo repo Git, push lên, điền tên hai người vào README, tag `Project` và `Owner` cho tài nguyên | 1 | Repo chạy được, README có tên 2 người, có mục deploy và cleanup |
| Tạo DynamoDB table, chốt partition key `docId`, ghi thử một item bằng CLI | 2 | `aws dynamodb get-item` đọc lại được item vừa ghi |
| Tạo Lambda khung, gắn LabRole, in thử biến môi trường | 1.5 | Function chạy được từ console |
| Chạy thử AnalyzeDocument với Queries trên 2 đến 3 mẫu, lưu response JSON | 3 | Có file response trong repo, hiểu được cấu trúc block QUERY và QUERY_RESULT |
| Viết worklog tuần 1 | 1.5 | Đủ 8 giờ, có bằng chứng |

Chỉ task chạy thử Textract cần file mẫu của SV1. Tự viết 3 câu hỏi query ngay trong lần gọi thử, không chờ `config/query-config.json`. Ba task còn lại làm song song được.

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
| Rà đáp án đúng trong `samples/ground-truth.csv`, bổ sung tài liệu mới sinh sau tuần 1 | 2.5 | Mỗi trường có giá trị kỳ vọng, không lệch với file mẫu |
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

## Phụ thuộc giữa các task

Phần lớn task chạy song song được. Chỗ dưới đây là những task thật sự phải chờ, kèm cách gỡ để người kia không ngồi không.

### Chốt trước khi tạo tài nguyên đầu tiên

Cả nhóm dùng chung một tài khoản Learner Lab. Nếu SV1 deploy ở tài khoản của SV1 còn SV2 deploy ở tài khoản của SV2 thì tài nguyên, log và ảnh chụp bằng chứng nằm ở hai Account ID khác nhau, không ghép thành một bài được, và mỗi người chỉ thấy nửa hệ thống khi vấn đáp. Chốt tài khoản nào dùng rồi mới tạo bucket, bảng DynamoDB hay Lambda.

### Tuần 1

| Task | Chờ gì | Nếu chưa có thì sao |
|---|---|---|
| SV2 chạy thử AnalyzeDocument | 2 đến 3 file mẫu của SV1 | Đã gỡ: `samples/` có sẵn 3 file, SV2 bắt đầu được ngay |
| SV1 kiểm tra LabRole và SNS | Không chờ ai, nhưng làm trước khi vẽ kiến trúc v1 | Không biết có dùng SNS được không thì vẽ sai luồng hoàn tất và phải vẽ lại ở tuần 2 |
| SV1 viết `config/query-config.json` | Nên đọc response JSON của SV2 trước | Alias đặt theo phỏng đoán dễ lệch với block `QUERY` thật, parser tuần 2 phải sửa lại |
| SV2 chốt schema DynamoDB (`docId` và các thuộc tính) | Không chờ ai | SV1 viết code ghi DynamoDB tuần 2 mà chưa biết key thì phải sửa cả hai bên. Chốt trong tuần 1, ghi vào README |

### Tuần 2, tuần nhiều phụ thuộc nhất

| Task | Chờ gì | Cách gỡ |
|---|---|---|
| SV1 dựng luồng async | Bucket S3 và file PDF nhiều trang của tuần 1, quyết định về LabRole | Đây là đường găng. Hai thứ kia phải xong trong tuần 1, không dời sang tuần 2 |
| SV1 viết parser kèm unit test | Response JSON SV2 lưu ở tuần 1 | Chưa có thì SV1 tự gọi một lần, hoặc test bằng response giả đúng cấu trúc block |
| SV1 ghi kết quả vào DynamoDB | Bảng và schema `docId` của SV2 | Không có bảng thì viết hàm ghi trước, chạy thử bằng bảng tạm |
| SV2 dựng API Gateway và tích hợp Lambda | Handler Lambda của SV1 | Chốt hợp đồng request/response ngay ngày đầu tuần 2: body gửi lên, mã trạng thái, các trường trả về. SV2 dựng route với Lambda giả trả dữ liệu mẫu, nối vào handler thật khi SV1 xong |
| SV2 làm giao diện | Cùng hợp đồng đó, và logic presigned URL do phía server sinh | Server sinh URL, client chỉ hiển thị. Không để client tự ký, vì khoá không được nằm trong trình duyệt |
| SV2 bật CORS | API đã deploy | Làm sau khi có endpoint thật, thử bằng trình duyệt chứ không chỉ bằng curl |
| SV2 đánh dấu confidence thấp | Ngưỡng do SV1 chốt trong code, và cách phân biệt "không tìm thấy" với "confidence bằng 0" | Thống nhất một con số ngưỡng và một quy ước trong tuần 2, cả hai dùng chung |
| SV2 đọc log theo `docId` (tuần 3) | Định dạng log do SV1 quyết trong code | Chốt format ngay tuần 2: mỗi dòng có `docId`, bước đang chạy, thời gian |

### Tuần 3

| Task | Chờ gì | Cách gỡ |
|---|---|---|
| SV1 viết template CloudFormation hoặc SAM | Mọi tài nguyên đã tồn tại và chạy đúng | Viết template tăng dần từ giữa tuần 2 cho từng tài nguyên đã có, đừng để cuối tuần 3 viết một lần rồi dò lỗi |
| SV2 dựng dashboard CloudWatch | Lambda của SV1 đã deploy và đang ghi log | Dashboard dựng được trước với Lambda khung có sẵn từ tuần 1 |
| SV2 kiểm tra bảo mật | Luồng presigned URL của SV1 | Kiểm tra sau khi luồng chạy, trước đó chỉ kiểm tra được bucket private |
| SV2 lọc Cost Explorer theo tag (tuần 4) | Tag `Project` và `Owner` gắn từ tài nguyên đầu tiên ở tuần 1 | Gắn tag ngay lúc tạo, không chờ template tuần 3. Tài nguyên tạo sớm mà thiếu tag thì chi phí sẽ không lọc ra được |

### Tuần 4 và thứ tự cuối kỳ

| Task | Chờ gì |
|---|---|
| SV1 đo độ chính xác | Pipeline chạy được, 30 file mẫu, raw JSON còn trên S3, `ground-truth.csv` đã rà |
| SV1 chạy AnalyzeDocument FORMS để so sánh | Cùng bộ tài liệu và cùng đáp án đúng với lần đo Queries |
| SV1 viết phần Implementation và Testing | Số liệu của chính SV1, cộng số chi phí và bảo mật của SV2 |
| SV2 viết phần bảo mật và chi phí | Ảnh evidence của tuần 3 |

Thứ tự cứng cuối kỳ: đo độ chính xác lần cuối, chụp Cost Explorer, quay video demo, rồi mới dọn dẹp. Dọn trước khi quay là mất bằng chứng, quay trước khi đo là phải quay lại.

### Không phụ thuộc, làm lúc nào cũng được

Viết worklog, ghi AI log, thu thập evidence, viết README, script cleanup, ghi chú Textract, đọc docs. Hai người không cần chờ nhau cho mấy việc này, làm rải trong tuần để đỡ dồn.
