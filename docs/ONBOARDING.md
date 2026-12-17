# Onboarding cho thành viên thứ hai

Đọc file này trước, khoảng 10 phút. Sau đó mở [PROJECT-NOTES.md](PROJECT-NOTES.md) để nắm luật của Learner Lab và deadline, rồi [TASKS.md](TASKS.md) để biết tuần này làm gì.

## Chuyện đang làm

Môn Điện toán đám mây (CLCO332779), nhóm 2 người, làm trong 4 tuần. Đề tài: dùng Amazon Textract Queries để lấy thông tin từ biểu mẫu hành chính đã scan (ngày, số tiền, tên), lưu kết quả vào DynamoDB, hiển thị trên giao diện kèm confidence, và so sánh với AnalyzeDocument FORMS.

Hai điều kiện không thể bỏ: mọi thứ phải chạy thật trong AWS Learner Lab, và cả hai phải giải thích được toàn bộ hệ thống khi vấn đáp. Vấn đáp chọn ngẫu nhiên 5 mục trong bài nộp, hỏi riêng từng người, không được hỏi đồng đội.

## Đọc theo thứ tự

1. [PROJECT-NOTES.md](PROJECT-NOTES.md): đề tài, giới hạn lab, timeline, thang điểm, các bẫy kỹ thuật
2. [TASKS.md](TASKS.md): việc của bạn theo tuần và ai sở hữu file nào
3. [../README.md](../README.md): cấu trúc repo, cách deploy và cleanup

Các task có căn cứ trích từ brief và rubric môn được đánh dấu theo mã nguồn trong [TASKS.md](TASKS.md); mã trỏ tới câu/section gốc tại [reference/PROJECT-BRIEF.md](reference/PROJECT-BRIEF.md). Các bước onboarding/kiến trúc như cấu hình CLI, `docId`, HTTP routes, presigned URL là hướng dẫn/thiết kế nhóm, không phải câu yêu cầu nguyên văn của giảng viên.

## Buổi đầu tiên, khoảng 1 giờ

1. Mở AWS Academy Learner Lab, vào AWS Details, copy credentials vào `~/.aws/credentials`.
2. Cài AWS CLI rồi chạy `aws sts get-caller-identity`. Kiểm tra region là `us-east-1`.
3. Clone repo, cài Python và boto3 (`pip install boto3`).
4. Thử quyền: `aws s3 ls` và `aws dynamodb list-tables` phải chạy được.
5. Điền tên bạn vào dòng đầu của `docs/ai-log/sv2.md` để cả nhóm biết ai là SV2.

Credential của lab hết hạn theo session. Mỗi lần mở lab phải lấy lại, không dùng lại cái cũ.

## File nào của ai

| File hoặc thư mục | Người sở hữu |
|---|---|
| `README.md`, `docs/PROJECT-NOTES.md`, `docs/ONBOARDING.md`, `docs/TASKS.md` | SV1 |
| `docs/ai-log/sv1.md` | SV1 |
| `docs/ai-log/sv2.md` | SV2 |
| `docs/reference/`, `docs/architecture/` | SV1 |
| `infra/` | SV1 |
| `src/backend/` | SV1 |
| `src/web/` | SV2 |
| `samples/`, `config/` | SV1 |
| `evidence/w<N>/sv1/` | SV1 |
| `evidence/w<N>/sv2/` | SV2 |

Chỉ sửa file trong cột của bạn. Cần sửa file của người kia thì nhắn trước và để người đó commit. Đây là cách duy nhất để hai người cùng commit lên `main` mà không conflict.

## Git

- `git pull --rebase` trước khi push.
- Commit nhỏ, message theo dạng `feat:`, `fix:`, `docs:`, `chore:`.
- Việc lớn thì tách nhánh riêng, ví dụ `sv2/api-gateway`, xong thì merge.
- Không commit credentials, `.env`, `labsuser.pem`, hay file response Textract lớn. Đưa vào `.gitignore`.
- Commit history phải có dấu vết cả hai người. Đừng để một người commit hộ.

## Năm điều không được làm

1. Không tạo IAM user, group hay role. Dùng LabRole có sẵn.
2. Không bật public cho bucket chứa tài liệu. Ảnh xem qua presigned URL.
3. Không commit key, mật khẩu, file pem lên Git hay vào báo cáo.
4. Không dùng CCCD, sổ đỏ, hợp đồng thật của bất kỳ ai. Chỉ dùng tài liệu tự soạn.
5. Không để tài nguyên chạy qua đêm. Xong buổi thì stop hoặc delete.

Chi tiết giới hạn của lab ở mục 2 của PROJECT-NOTES.md. Vượt số instance hoặc hết credit là mất cả account.

## Xong tuần 1 nghĩa là gì

Checkpoint tối thiểu theo guide môn là ở §3, Week 1: sơ đồ kiến trúc, lý do chọn dịch vụ, Git/tag plan, tài nguyên nền và worklog. Đối chiếu locator `G31` trong `docs/reference/PROJECT-BRIEF.md`.

Nhóm có thể làm thêm prototype trong tuần 1 theo [TASKS.md](TASKS.md): thử Textract Queries, lưu response và ghi thử DynamoDB. Đây là cách nhóm giảm rủi ro cho tuần 2, không phải checkpoint bắt buộc nguyên văn trong guide. Worklog ≥8 giờ mỗi SV và evidence theo rubric là yêu cầu gốc.

## Khi bí

Ghi lỗi vào worklog, mục "lỗi gặp và cách sửa", trước khi hỏi. Vấn đáp hay hỏi đúng mục đó, và người sửa được lỗi thật thường nhớ lâu hơn người chép code chạy được.
