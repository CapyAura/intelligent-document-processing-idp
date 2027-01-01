# WORKLOG SV2 – TUẦN 4

**Thời gian tuần:** 25/12/2026 – 01/01/2027
**Sinh viên:** Phạm Nguyễn Vương Quốc – 24110126
**Đề tài:** Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries
**Repository:** `intelligent-document-processing-idp`
**Trạng thái:** Hoàn thành các hạng mục SV2 trong phạm vi tuần 4; đã quay demo và cleanup AWS.

## 1. Công việc đã thực hiện

| STT | Ngày thực hiện | Hạng mục | Nội dung thực hiện | Kết quả / Evidence | Giờ thực tế |
|---:|---|---|---|---|---:|
| 1 | 25/12–29/12/2026 | Cost Explorer | Kiểm tra chi phí AWS theo Service trong khoảng 04/12/2026–29/12/2026, Region `us-east-1`; tải CSV để phân tích. | `evidence/w4/sv2/01-cost-explorer-by-service.jpg`; `costs.csv` | Chưa ghi nhận |
| 2 | 29/12/2026 | Cost per Document | Dùng DynamoDB Scan lọc item `status = DONE` và `createdAt` trong khoảng đã chọn. Kết quả `Count = 6`, `ScannedCount = 9`; tính chi phí bình quân theo tổng chi phí Cost Explorer chia cho 6 item. | `02-dynamodb-processed-documents.jpg`; `03-cost-per-document-calculation.jpg` | Chưa ghi nhận |
| 3 | 25/12–29/12/2026 | Cost Allocation Tags | Kiểm tra Cost Allocation Tags trong Billing. AWS hiển thị Access denied vì quản lý tag ở payer account; danh sách hiện 0 tag. Ghi nhận hạn chế quyền, không thể tự kích hoạt tag trong Learner Lab. | `04-cost-allocation-tags-access-denied.jpg` | Chưa ghi nhận |
| 4 | 25/12–31/12/2026 | Security Review | Rà soát cấu hình S3, Lambda, DynamoDB, API Gateway, IAM, HTTPS, SigV4 và presigned URL; ghi nhận các giới hạn xác minh IAM, API Gateway chưa có authorization và thời hạn presigned URL 900 giây. | `evidence/w3/sv2/`; nội dung tại `docs/reports/sv2-tuan-4.md` | Chưa ghi nhận |
| 5 | 25/12/2026–01/01/2027 | Security & Cost Report | Tổng hợp kết quả Security Review, Cost Analysis, Cost per Document, hạn chế Cost Allocation Tags và đề xuất tối ưu chi phí. | `docs/reports/sv2-tuan-4.md` | Chưa ghi nhận |
| 6 | 01/01/2027 | Demo recording | Hoàn thành quay video demo Week 4 sau khi chuẩn bị nội dung trình bày. | `evidence/w4/sv2/video_demo_sv2_w4.mp4` | Chưa ghi nhận |
| 7 | 01/01/2027 | Kiểm tra tài nguyên trước cleanup | Xác nhận AWS account SV2, Region `us-east-1`; kiểm tra API Gateway, Lambda, DynamoDB, S3 và CloudWatch để xác định phạm vi tài nguyên cần cleanup. | Kết quả kiểm tra bằng AWS CLI | Chưa ghi nhận |
| 8 | 01/01/2027 | Cleanup S3 | Kiểm tra object versions và delete markers; tạo manifest gồm 19 entries hợp lệ; xóa các version và xác minh bucket không còn version/delete marker trước khi xóa bucket. | AWS CLI `delete-objects`, `list-object-versions`, `delete-bucket`, `head-bucket` | Chưa ghi nhận |
| 9 | 01/01/2027 | Cleanup AWS services | Xóa API Gateway `idp-sv2-api`, Lambda `idp-api`, DynamoDB `idp-documents`, hai CloudWatch Alarms, Dashboard `idp-sv2-week3` và Log Group `/aws/lambda/idp-api`. | AWS CLI deletion và verification outputs | Chưa ghi nhận |
| 10 | 01/01/2027 | Final cleanup verification | Kiểm tra lại toàn bộ tài nguyên đã xóa trên account `975050051635`, Region `us-east-1`. Giữ nguyên IAM Role `LabRole` vì có thể là tài nguyên dùng chung của Learner Lab. | Kết quả xác minh API Gateway, Lambda, DynamoDB, S3 và CloudWatch | Chưa ghi nhận |

## 2. Kết quả cleanup AWS

| Tài nguyên | Tên/ID | Trạng thái cuối cùng |
|---|---|---|
| API Gateway | `idp-sv2-api` / `33vhdfymn6` | Đã xóa – `NotFoundException` |
| Lambda | `idp-api` | Đã xóa – `ResourceNotFoundException` |
| DynamoDB | `idp-documents` | Đã xóa – `ResourceNotFoundException` |
| S3 | `idp-docs-975050051635` | Đã xóa – `404 Not Found` |
| CloudWatch Alarm | `idp-lambda-errors-alarm` | Đã xóa |
| CloudWatch Alarm | `idp-lambda-duration-alarm` | Đã xóa |
| CloudWatch Dashboard | `idp-sv2-week3` | Đã xóa – `DashboardEntries: []` |
| CloudWatch Log Group | `/aws/lambda/idp-api` | Đã xóa – `logGroups: []` |

Trước khi xóa bucket S3, SV2 đã kiểm tra danh sách versions và delete markers. Manifest xóa có 19 entries; sau thao tác xóa, phản hồi `list-object-versions` không còn thuộc tính `Versions` và `DeleteMarkers`. Bucket sau đó được xóa thành công và xác minh bằng `head-bucket` trả về `404 Not Found`.

**IAM Role `LabRole` được giữ nguyên**, không đưa vào phạm vi cleanup.

## 3. Tổng hợp thời gian

| Nhóm công việc | Ngày thực hiện đã xác nhận | Giờ thực tế |
|---|---|---:|
| Cost Explorer và Cost per Document | 25/12–29/12/2026 | Chưa ghi nhận |
| Cost Allocation Tags | 25/12–29/12/2026 | Chưa ghi nhận |
| Security Review | 25/12–31/12/2026 | Chưa ghi nhận |
| Security & Cost Report | 25/12/2026–01/01/2027 | Chưa ghi nhận |
| Demo recording | 01/01/2027 | Chưa ghi nhận |
| Kiểm tra và cleanup AWS | 01/01/2027 | Chưa ghi nhận |
| **Tổng giờ thực tế** | **25/12/2026–01/01/2027** | **Chưa thể tổng kết** |

**Lưu ý về thời gian:** Các ngày thực hiện ở trên được tổng hợp theo tiến trình công việc đã xác nhận. Số giờ thực tế chưa có nhật ký thời lượng đầy đủ nên không tự điền số giờ ước lượng vào worklog. Cần đối chiếu lịch làm việc hoặc ghi chép cá nhân trước khi khai báo tổng giờ chính thức.

## 4. Ghi chú

- Cost Allocation Tags không thể kích hoạt trong tài khoản hiện tại do quyền quản lý thuộc payer account.
- Cost per Document là phép tính tổng chi phí theo phạm vi Cost Explorer đã chọn chia cho 6 item DONE; chưa xác nhận toàn bộ chi phí chỉ thuộc riêng dự án IDP.
- Security Review ghi nhận các giới hạn về IAM policy, API Gateway authorization và presigned URL.
- Demo recording đã hoàn thành trước khi cleanup AWS.
- Cleanup các tài nguyên chính thuộc phạm vi SV2 đã hoàn thành và được xác minh bằng AWS CLI.
- IAM Role `LabRole` được giữ nguyên vì có thể được sử dụng chung trong AWS Academy Learner Lab.
- AI log cần phản ánh các hoạt động AI thực tế đã hỗ trợ trong tuần 4; giữ nguyên các nội dung Weeks 1–3.
