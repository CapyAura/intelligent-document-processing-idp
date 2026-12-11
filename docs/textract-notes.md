# Ghi chú Textract Queries

Ghi lại những gì đã đối chiếu trên tài liệu AWS, phục vụ task tuần 1 và phần phương pháp của báo cáo. Mọi con số dưới đây lấy từ trang AWS ghi ở cuối; kiểm tra lại trước khi deploy vì hạn mức dịch vụ có thể đổi.

## API và luồng gọi

- Queries là một `FeatureType` của `AnalyzeDocument`, không phải API riêng. Gọi `AnalyzeDocument` với `FeatureTypes=["QUERIES"]` và danh sách `Queries`.
- API đồng bộ chỉ nhận bytes (JPEG/PNG/PDF/TIFF một trang). PDF nhiều trang phải dùng `StartDocumentAnalysis` + `GetDocumentAnalysis`, tài liệu nằm trên S3.
- Kết quả async có thể phân trang qua nhiều lần `GetDocumentAnalysis`; AWS khuyến nghị nhận thông báo hoàn tất qua SNS thay vì poll liên tục. `NotificationChannel` bắt buộc có `RoleArn` mà `textract.amazonaws.com` được phép assume — Lab không cho tạo role mới nên phải kiểm tra trust policy của LabRole trước.

## Cấu trúc kết quả

- Mỗi câu hỏi trả về một block `QUERY`: `Query` (nội dung câu hỏi) và `Alias` (nhãn do mình đặt, để map kết quả về trường).
- Kết quả nằm ở block `QUERY_RESULT` con, có `Text` và `Confidence`. Block này có quan hệ tới các `WORD` nên lấy được bounding box nếu cần tô sáng.
- Câu hỏi không khớp gì: không có `QUERY_RESULT`, hoặc có nhưng `Text` rỗng. Hệ thống phải phân biệt "không tìm thấy" với "tìm thấy nhưng confidence thấp" — đây là đầu vào cho Phase 3.

## Giới hạn

| | Đồng bộ | Bất đồng bộ |
|---|---:|---:|
| Query tối đa mỗi trang | 15 | 30 |

Vượt thì phải chia batch theo trang. `config/query-config.json` hiện có nhiều nhất 18 query/loại giấy tờ, nằm trong hạn mức async; các loại một trang đều ≤14.

## Ngôn ngữ

Bảng ngôn ngữ AWS chia làm ba nhóm:

| Nhóm | Tính năng | Ngôn ngữ |
|---|---|---|
| 1 | `AnalyzeDocument – Queries`, `StartDocumentAnalysis – Queries` | Chỉ tiếng Anh |
| 2 | `AnalyzeDocument – Forms`, `StartDocumentAnalysis – Forms` | Anh, Pháp, Đức, Ý, Bồ Đào Nha, Tây Ban Nha |
| 3 | Tables, Signatures, Layout, `DetectDocumentText` | Hơn 40 ngôn ngữ |

Tiếng Việt không có trong danh sách nào. Ngôn ngữ duy nhất dùng được cho cả Queries và FORMS là tiếng Anh, nên bộ 30 mẫu sinh bằng tiếng Anh. Bảng của nhóm so sánh tuần 4 chỉ có nghĩa khi cả hai lần đo chạy trên cùng bộ tiếng Anh này.

## Ảnh hưởng tới cách chấm điểm

- Một số mẫu có nhiều trường cùng tên cột trong `ground-truth.csv`: hợp đồng dịch vụ có `company_name`, `tax_id`, `address`, `authorized_representative` của cả hai bên; hợp đồng thuê có `address` của bên cho thuê và bên thuê. Alias trong query config tách theo bên (`party_a_*`, `lessee_*`…), còn chấm điểm thì so với dòng ground truth tương ứng của bên đó, không gộp.
- Ngày trong mẫu ghi MM/DD/YYYY, tiền ghi `USD 1,234`. Parser tuần 2 phải chuẩn hóa trước khi so khớp, nếu không sẽ báo sai dù Textract đọc đúng.

## Nguồn

- [AnalyzeDocument](https://docs.aws.amazon.com/textract/latest/dg/API_AnalyzeDocument.html)
- [Queries trong AnalyzeDocument](https://docs.aws.amazon.com/textract/latest/dg/querying-document.html)
- [Đồng bộ](https://docs.aws.amazon.com/textract/latest/dg/sync.html) và [bất đồng bộ](https://docs.aws.amazon.com/textract/latest/dg/async.html)
- [Luồng async và SNS](https://docs.aws.amazon.com/textract/latest/dg/api-async.html)
- [Hạn mức tài liệu](https://docs.aws.amazon.com/textract/latest/dg/limits-document.html)
- [Ngôn ngữ hỗ trợ](https://docs.aws.amazon.com/textract/latest/dg/supported-languages.html)
