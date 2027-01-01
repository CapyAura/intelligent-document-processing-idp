# BÁO CÁO TUẦN 4 – SV2: BẢO MẬT, CHI PHÍ VÀ CLEANUP

**Thời gian:** 25/12/2026 – 01/01/2027
**Đề tài:** Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries (CLCO332779)
**Sinh viên:** Phạm Nguyễn Vương Quốc – 24110126
**Repo:** https://github.com/CapyAura/intelligent-document-processing-idp
**Môi trường:** AWS Academy Learner Lab, account SV2, region `us-east-1`

## 1. Mục tiêu

Theo `docs/TASKS.md`, SV2 phụ trách tổng hợp chi phí AWS theo service/tag và kỳ báo cáo, tính chi phí bình quân trên mỗi tài liệu, đề xuất tối ưu chi phí, viết phần bảo mật và chi phí cho báo cáo, dọn dẹp tài nguyên sau demo, đồng thời phối hợp xây dựng kịch bản và quay demo live trong thời lượng tối đa 10 phút.

Trong tuần 4, SV2 thực hiện các công việc:
- Rà soát cấu hình bảo mật của các dịch vụ AWS trong phạm vi dự án.
- Phân tích chi phí AWS bằng Cost Explorer.
- Thống kê số tài liệu đã xử lý thành công và tính chi phí bình quân.
- Kiểm tra khả năng sử dụng Cost Allocation Tags.
- Tổng hợp Security Review và Cost Analysis.
- Hoàn thành quay video demo.
- Cleanup tài nguyên AWS thuộc phạm vi SV2 sau demo và xác minh trạng thái sau khi xóa.

## 2. Security Review

### 2.1. IAM và quyền truy cập

- Lambda `idp-api` sử dụng role `LabRole` có sẵn của AWS Academy Learner Lab; nhóm không tạo IAM role riêng.
- Trong quá trình rà soát, quyền đọc chi tiết một số IAM policy bị giới hạn bởi explicit deny đối với `iam:GetPolicy`.
- Vì vậy, SV2 chưa thể xác minh đầy đủ nội dung tất cả policy và chưa kết luận cấu hình IAM đạt Least Privilege.
- API Gateway được cấu hình `AuthorizationType: NONE`; các route API chưa có cơ chế xác thực người dùng như Cognito, IAM authorization hoặc Lambda authorizer. Đây là giới hạn của môi trường demo, không nên xem là cấu hình phù hợp để đưa ứng dụng ra production.

### 2.2. Bảo vệ dữ liệu và mã hóa

Trước khi cleanup, các cấu hình đã được kiểm tra và ghi nhận:

- Bucket S3 tài liệu `idp-docs-975050051635` được cấu hình private và bật cả bốn tùy chọn S3 Block Public Access.
- S3 Versioning được bật.
- S3 default encryption sử dụng SSE-S3 (`AES256`).
- CORS của bucket được cấu hình cho origin frontend đã dùng trong kiểm thử, với method `PUT`/`GET`, header `Content-Type` và `MaxAgeSeconds` 600. CORS chỉ kiểm soát hành vi truy cập từ trình duyệt; không thay thế cơ chế xác thực và phân quyền.
- API Gateway sử dụng endpoint HTTPS. Luồng upload dùng presigned URL S3 qua HTTPS; request PUT đã được kiểm tra thành công.
- DynamoDB `idp-documents` không được mở public. Việc mã hóa at rest được đối chiếu theo evidence đã lưu tại `evidence/w3/sv2/09-dynamodb-security.jpg`; không suy diễn loại khóa nếu evidence không thể hiện rõ.

### 2.3. Presigned URL

- Cấu hình backend sử dụng `PRESIGN_EXPIRES = 900`, tương đương 15 phút.
- Giá trị này khác với ghi chú 5 phút trong profile/task của nhóm.
- SV2 ghi nhận đây là điểm chưa thống nhất và không tự ý thay đổi để tránh ảnh hưởng luồng upload đang hoạt động.
- Đây là vấn đề cần nhóm xác nhận trước khi thay đổi cấu hình trong môi trường triển khai tiếp theo.

### 2.4. Secrets

- Các dịch vụ AWS trong luồng hiện tại được gọi bằng quyền của `LabRole`.
- Không ghi nhận API key bên thứ ba hoặc mật khẩu cơ sở dữ liệu do ứng dụng quản lý trong phạm vi kiểm tra.
- Các biến môi trường Lambda được dùng cho cấu hình vận hành như tên bảng, tên bucket, origin, ngưỡng confidence và giới hạn upload; không ghi nhận giá trị credential trong các biến này.
- Không kết luận rằng toàn bộ môi trường không có secret ngoài phạm vi kiểm tra. Credential Learner Lab phải tiếp tục được giữ ngoài repository và không đưa vào source/evidence.

### 2.5. Giới hạn Cost Allocation Tags

SV2 mở trang **Billing and Cost Management → Cost Allocation Tags** và nhận thông báo:

`Access denied — Cost allocation tags are managed at the payer account level.`

Trang cũng hiển thị `Cost allocation tags (0)`.

Do quyền quản lý tag thuộc payer account, tài khoản Learner Lab SV2 hiện tại không thể tự kích hoạt hoặc quản lý Cost Allocation Tags tại trang này.

Do đó:
- SV2 không thể xác minh hoặc thiết lập việc phân bổ chi phí theo `Project` và `Owner` từ giao diện Billing hiện tại.
- Phần Cost Analysis sử dụng Cost Explorer theo service và Region thay thế.
- Số liệu được báo cáo không được khẳng định là chi phí riêng của dự án IDP nếu chưa có phương pháp phân bổ hoặc đối chiếu độc lập.

## 3. Cost Analysis

### 3.1. Phạm vi thống kê

- Nguồn: file CSV tải từ AWS Cost Explorer (`evidence/w4/sv2/costs.csv`).
- Khoảng thời gian đã chọn: 04/12/2026 – 29/12/2026.
- Granularity: Monthly.
- Group by: Service.
- Region: `us-east-1` (US East – N. Virginia).

CSV có dòng `Service total` và một dòng ngày `2026-12-04` mang cùng giá trị tổng. Đây là dòng tổng hợp và dòng dữ liệu kỳ, không phải hai khoản chi phí độc lập; không cộng hai dòng này với nhau.

### 3.2. Chi phí theo dịch vụ

| AWS service | Chi phí (USD) |
|---|---:|
| Amazon Textract | 0.205 |
| Amazon CloudWatch | 0.04530364 |
| Amazon S3 | 0.0003386718 |
| Amazon API Gateway | 0.000147 |
| Amazon DynamoDB | 0.000032625 |
| AWS Key Management Service | 0.000006 |
| AWS CloudFormation | 0 |
| AWS Glue | 0 |
| AWS Lambda | 0 |
| Amazon SNS | 0 |
| **Tổng theo CSV** | **0.2508279368** |

Trong phạm vi CSV, Textract là dịch vụ có chi phí lớn nhất, khoảng 81.73% tổng chi phí; CloudWatch khoảng 18.06%. Các tỷ lệ này được tính từ số liệu CSV và có thể chịu ảnh hưởng bởi phạm vi lọc Cost Explorer.

### 3.3. Số tài liệu và chi phí bình quân

SV2 dùng AWS CLI DynamoDB Scan trên bảng `idp-documents`, với điều kiện:

- `status = DONE`.
- `createdAt` nằm trong khoảng `2026-12-04` đến mốc `2026-12-30` theo điều kiện lọc đã sử dụng.

Kết quả thực tế:

| Chỉ số | Kết quả |
|---|---:|
| `Count` | 6 |
| `ScannedCount` | 9 |

`Count = 6` là số item thỏa điều kiện lọc tại thời điểm Scan; `ScannedCount = 9` là số item đã được đọc để áp dụng filter. Đây là số item đang có trạng thái `DONE` và có `createdAt` trong khoảng đã lọc, không nhất thiết là số tài liệu hoàn thành trong kỳ nếu trạng thái được cập nhật sau ngày tạo.

Công thức:

\[
\text{Cost per Document}
= \frac{\text{Tổng chi phí theo phạm vi Cost Explorer}}{\text{Số item DONE được đếm}}
\]

\[
= \frac{0.2508279368}{6}
= 0.0418046561\ \text{USD/document}
\]

Kết quả xấp xỉ **0.0418 USD/document**.

**Giả định và giới hạn:** Đây là chi phí bình quân bằng tổng chi phí trong phạm vi Cost Explorer đã chọn chia cho 6 item DONE. Do chưa phân bổ được chi phí bằng Cost Allocation Tags, không thể xác nhận toàn bộ `0.2508279368 USD` chỉ phát sinh từ tài nguyên IDP. Chỉ số này cũng không phải đơn giá riêng của Textract hay chi phí cho một lần gọi API.

### 3.4. Đề xuất tối ưu chi phí

1. Tránh gọi Textract lặp lại cho cùng một tài liệu khi kết quả đã được lưu và không có yêu cầu phân tích lại.
2. Theo dõi số lượt gọi Textract, số tài liệu xử lý thành công và số lần retry để giải thích biến động chi phí.
3. Thiết lập retention phù hợp cho CloudWatch Logs sau khi thống nhất yêu cầu lưu bằng chứng.
4. Áp dụng S3 lifecycle và cleanup phù hợp với chính sách lưu giữ tài liệu và yêu cầu nộp bài.
5. Khi có quyền payer account, kích hoạt Cost Allocation Tags `Project`/`Owner` và dùng Cost Explorer để tách chi phí dự án khỏi hoạt động khác trong account.
6. Kiểm tra Cost Explorer sau khi có độ trễ cập nhật dữ liệu; không coi số 0 hoặc số liệu chưa cập nhật là bằng chứng chắc chắn rằng dịch vụ không phát sinh chi phí.

## 4. Demo và Cleanup AWS

### 4.1. Demo

- SV2 đã hoàn thành quay video demo sau khi chuẩn bị nội dung trình bày.
- Việc cleanup được thực hiện sau khi demo đã quay xong.
- Video demo được lưu trong bộ evidence Week 4 theo cấu trúc nhóm sử dụng.

### 4.2. Phạm vi cleanup

Cleanup được thực hiện trên AWS account `975050051635`, Region `us-east-1`, bằng profile `learner-lab`.

Trước khi xóa S3 bucket, SV2 kiểm tra object versions và delete markers. Manifest xóa được tạo với 19 entries hợp lệ. Sau khi xóa, lệnh `list-object-versions` trả về JSON không có thuộc tính `Versions` hoặc `DeleteMarkers`, xác nhận không còn version hoặc delete marker trong bucket.

Sau đó SV2 xóa các tài nguyên thuộc phạm vi SV2:

| Tài nguyên | Tên/ID | Kết quả xác minh |
|---|---|---|
| API Gateway REST API | `idp-sv2-api` / `33vhdfymn6` | `NotFoundException` |
| Lambda | `idp-api` | `ResourceNotFoundException` |
| DynamoDB | `idp-documents` | `ResourceNotFoundException` |
| S3 bucket | `idp-docs-975050051635` | `HeadBucket` trả về `404 Not Found` |
| CloudWatch Alarm | `idp-lambda-errors-alarm` | Không còn trong `MetricAlarms` |
| CloudWatch Alarm | `idp-lambda-duration-alarm` | Không còn trong `MetricAlarms` |
| CloudWatch Dashboard | `idp-sv2-week3` | `DashboardEntries: []` |
| CloudWatch Log Group | `/aws/lambda/idp-api` | `logGroups: []` |

### 4.3. Kết quả cleanup

SV2 đã xác minh lại các tài nguyên sau khi xóa:

- API Gateway không còn tồn tại.
- Lambda `idp-api` không còn tồn tại.
- DynamoDB `idp-documents` không còn tồn tại.
- S3 bucket không còn tồn tại.
- Hai CloudWatch Alarms không còn tồn tại.
- CloudWatch Dashboard không còn tồn tại.
- CloudWatch Log Group không còn tồn tại.

AWS account được xác nhận là `975050051635`, Region `us-east-1`.

**IAM Role `LabRole` được giữ nguyên**, không xóa vì đây là role có sẵn của AWS Academy Learner Lab và có thể được dùng chung ngoài phạm vi tài nguyên SV2.

Kết luận: cleanup các tài nguyên AWS chính thuộc phạm vi SV2 đã hoàn thành và được xác minh bằng AWS CLI.

## 5. Evidence tham chiếu

| Evidence | Nội dung |
|---|---|
| `evidence/w3/sv2/04-s3-public-access.jpg` | S3 Block Public Access |
| `evidence/w3/sv2/05-s3-versioning.jpg` | S3 Versioning |
| `evidence/w3/sv2/06-s3-encryption.jpg` | S3 encryption at rest |
| `evidence/w3/sv2/07-lambda-configuration.jpg` | Lambda configuration |
| `evidence/w3/sv2/08-lambda-permission.jpg` | Lambda permission |
| `evidence/w3/sv2/09-dynamodb-security.jpg` | DynamoDB security configuration |
| `evidence/w3/sv2/10-api-gateway-authorization.jpg` | API Gateway authorization |
| `evidence/w3/sv2/12-iam-role-policies.jpg` | IAM role/policies và giới hạn quyền đọc policy |
| `evidence/w3/sv2/13-s3-cors-configuration.jpg` | S3 CORS |
| `evidence/w3/sv2/14-api-gateway-https.jpg` | API Gateway HTTPS |
| `evidence/w3/sv2/15.2-s3-presigned-url-https.jpg` | Presigned URL upload qua HTTPS |
| `evidence/w3/sv2/16-s3-sigv4-configuration.jpg` | Cấu hình SigV4 |
| `evidence/w3/sv2/17-presigned-url-expiration.jpg` | Thời hạn presigned URL 900 giây |
| `evidence/w4/sv2/01-cost-explorer-by-service.jpg` | Cost Explorer theo service/Region |
| `evidence/w4/sv2/02-dynamodb-processed-documents.jpg` | Kết quả đếm item DONE |
| `evidence/w4/sv2/03-cost-per-document-calculation.jpg` | Phép tính Cost per Document |
| `evidence/w4/sv2/04-cost-allocation-tags-access-denied.jpg` | Billing báo Access denied ở Cost Allocation Tags |
| `evidence/w4/sv2/video_demo_sv2_w4.mp4` | Video demo Week 4, nếu file được giữ trong repository |
| `evidence/w4/sv2/05-aws-cleanup-verification.jpg` | Ảnh xác minh cleanup cuối cùng |

Evidence phải là ảnh chụp thật, không chỉnh sửa/crop, và nên hiển thị Account ID, Region cùng thời gian theo yêu cầu trong `docs/TASKS.md`.

## 6. Kết luận và giới hạn

Trong tuần 4, SV2 đã hoàn thành Security Review, Cost Analysis, tính Cost per Document, ghi nhận giới hạn Cost Allocation Tags, quay video demo và cleanup các tài nguyên AWS chính thuộc phạm vi SV2.

Các giới hạn còn được ghi nhận:

- Chưa thể lọc chi phí bằng Cost Allocation Tags do quyền quản lý thuộc payer account.
- Chưa thể xác minh đầy đủ IAM policy do explicit deny đối với `iam:GetPolicy`.
- API Gateway chưa có cơ chế authorization ở cấu hình demo.
- Presigned URL hiện có thời hạn 900 giây, khác ghi chú 5 phút của nhóm.
- Cost per Document là chỉ số ước tính theo phạm vi Cost Explorer chia cho số item DONE, không phải chi phí chính xác riêng của dự án.

Các phần benchmark Queries/FORMS và báo cáo tổng thể cần được đối chiếu với SV1 trước khi hoàn thiện báo cáo cuối kỳ.

## 7. Thời gian thực hiện và khai báo AI

Thời gian thực hiện theo tuần: **25/12/2026 – 01/01/2027**.

Các mốc công việc đã xác nhận:
- **29/12/2026:** thực hiện phần thống kê tài liệu DONE và tính Cost per Document.
- **01/01/2027:** thực hiện các thao tác demo/CloudWatch liên quan và cleanup AWS.
- **25/12/2026 – 01/01/2027:** hoàn thiện các hạng mục Security Review, Cost Analysis và báo cáo tuần 4.

Số giờ thực tế chi tiết được quản lý trong `docs/worklog/sv2-tuan-4.md`. Không sử dụng số giờ ước lượng thay cho thời gian thực tế chưa được ghi nhận.

Các prompt, công cụ/model, phần AI hỗ trợ và kết quả kiểm tra được ghi trong `docs/ai-log/sv2.md`.
