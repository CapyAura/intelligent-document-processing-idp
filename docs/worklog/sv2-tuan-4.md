# Worklog SV2 – Tuần 4 (bản tạm thời)

**Thời gian tuần:** 25/12/2026 – 01/01/2027
**Sinh viên:** SV2
**Trạng thái:** Bản tạm thời – sẽ cập nhật sau khi hoàn thành demo và cleanup AWS.

> Worklog này ghi nhận các phần SV2 đã thực hiện đến thời điểm hiện tại. Số giờ thực tế chưa được tự điền khi chưa có xác nhận/tổng kết. Các công việc demo và cleanup được để trạng thái chờ, sẽ bổ sung sau khi hoàn thành.

## 1. Công việc đã thực hiện

| STT | Hạng mục | Nội dung thực hiện | Kết quả / evidence | Giờ thực tế |
|---:|---|---|---|---:|
| 1 | Cost Explorer | Kiểm tra chi phí AWS theo Service trong khoảng 04/12/2026–29/12/2026, với Region `us-east-1`; tải dữ liệu CSV để phân tích. | `evidence/w4/sv2/01-cost-explorer-by-service.jpg`; `evidence/w4/sv2/costs.csv` | Chưa tổng kết |
| 2 | Cost per Document | Dùng DynamoDB Scan lọc item có `status = DONE` và `createdAt` trong khoảng thời gian đã chọn. Kết quả `Count = 6`, `ScannedCount = 9`; tính chi phí bình quân theo tổng chi phí Cost Explorer chia cho 6 item. | `evidence/w4/sv2/02-dynamodb-processed-documents.jpg`; `evidence/w4/sv2/03-cost-per-document-calculation.jpg` | Chưa tổng kết |
| 3 | Cost Allocation Tags | Kiểm tra Cost Allocation Tags trong Billing. AWS hiển thị Access denied vì quản lý tag ở payer account; danh sách hiện 0 tag. Ghi nhận hạn chế quyền, không thể tự kích hoạt tag trong Learner Lab hiện tại. | `evidence/w4/sv2/04-cost-allocation-tags-access-denied.jpg` | Chưa tổng kết |
| 4 | Security Review | Rà soát cấu hình S3, Lambda, DynamoDB, API Gateway, IAM, HTTPS, SigV4 và presigned URL; ghi nhận các giới hạn xác minh IAM, API Gateway chưa có authorization và thời hạn presigned URL hiện là 900 giây. | `evidence/w3/sv2/`; nội dung tổng hợp tại `docs/reports/sv2-tuan-4.md` | Chưa tổng kết |
| 5 | Security & Cost Report | Tổng hợp kết quả Security Review, Cost Analysis, Cost per Document, hạn chế Cost Allocation Tags và đề xuất tối ưu chi phí. | `docs/reports/sv2-tuan-4.md` | Chưa tổng kết |

## 2. Công việc chưa hoàn thành

| STT | Hạng mục | Công việc dự kiến | Trạng thái | Giờ thực tế |
|---:|---|---|---|---:|
| 1 | Demo script và recording | Phối hợp SV1 hoàn thiện kịch bản, thực hiện demo live và quay video theo thời lượng yêu cầu. | Chờ SV1 hoàn thành phần việc liên quan | Chưa thực hiện |
| 2 | Cleanup AWS | Sao lưu dữ liệu cần giữ, xác nhận phạm vi tài nguyên với nhóm, cleanup sau demo và kiểm tra kết quả. | Chưa thực hiện – để sau demo | Chưa thực hiện |

## 3. Tổng hợp thời gian

| Nhóm công việc | Giờ thực tế |
|---|---:|
| Cost Explorer và Cost per Document | Chưa tổng kết |
| Security Review | Chưa tổng kết |
| Security & Cost Report | Chưa tổng kết |
| Demo script và recording | Chưa thực hiện |
| Cleanup AWS | Chưa thực hiện |
| **Tổng giờ thực tế** | **Sẽ cập nhật sau** |

Không sử dụng giờ kế hoạch trong `docs/TASKS.md` thay cho giờ thực tế. Sau khi quay demo và cleanup AWS, cập nhật ngày thực hiện, nội dung, evidence và số giờ thực tế cho hai hạng mục còn lại; sau đó tính lại tổng giờ tuần 4.

## 4. Ghi chú

- Cost Allocation Tags không thể kích hoạt trong tài khoản hiện tại do quyền quản lý thuộc payer account; đây là hạn chế quyền truy cập, không phải hạng mục SV2 đã cấu hình thành công.
- Cost per Document hiện là phép tính tổng chi phí theo phạm vi Cost Explorer đã chọn chia cho 6 item DONE; chưa xác nhận toàn bộ chi phí chỉ thuộc riêng dự án IDP.
- Worklog này là bản tạm thời, cần cập nhật trước khi nộp báo cáo tuần 4.
