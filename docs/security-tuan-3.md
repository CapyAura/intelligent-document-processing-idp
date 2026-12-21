# Rà soát bảo mật tuần 3 - SV1

Phạm vi: [infra/template.yaml](../infra/template.yaml) và các tài nguyên đang chạy trong account Learner Lab (S3, DynamoDB, Lambda, API Gateway, CloudWatch Logs).

## Quyền và IAM

- Không tạo IAM user, group, role hay access key. Lambda dùng `LabRole` có sẵn của Learner Lab (`arn:aws:iam::<account-id>:role/LabRole`), template không tạo tài nguyên `AWS::IAM::*`.
- `LabRole` cấp quyền rộng cho toàn bộ dịch vụ lab, nên chưa đạt least privilege theo từng dịch vụ. Trong phạm vi môn học không tạo được role riêng để siết lại; muốn least privilege thật thì phải tạo role chỉ có `s3:*` trên hai bucket, `dynamodb:*` trên bảng `idp-documents`, `textract:AnalyzeDocument`/`StartDocumentAnalysis`/`GetDocumentAnalysis`, `logs:CreateLogStream`/`PutLogEvents` trên log group của function.
- Code và template không chứa credential. Credential AWS chỉ nằm trong `~/.aws/credentials` của máy chạy lệnh, không nằm trong repo (`.gitignore` chặn `.aws/`, `.env`, `*.pem`, `src/web/config.js`).
- API Gateway để `AuthorizationType: NONE`, ai có URL cũng gọi được. Đây là demo môn học, chưa có đăng nhập; docId là UUID v4 khó đoán nên không liệt kê được tài liệu người khác. Thêm auth (IAM, Cognito hoặc Lambda authorizer) nếu đưa ra ngoài phạm vi demo.

## Mã hóa và quyền truy cập dữ liệu

- Bucket tài liệu `idp-docs-<account-id>`: private, bật đủ 4 mục Block Public Access, bật versioning, mã hóa SSE-S3 (`AES256`). Không có bucket policy public. CORS chỉ cho origin của bucket web, method `PUT`/`GET`, header `content-type`, max age 600 giây.
- Bucket web `idp-web-<account-id>`: public có chủ đích để chạy static website; bucket policy chỉ cho `s3:GetObject` trên `arn:aws:s3:::idp-web-<account-id>/*`, không cho `ListBucket`, `PutObject`, `DeleteObject`. Mã hóa SSE-S3.
- Bảng DynamoDB `idp-documents`: bật mã hóa at rest (`SSESpecification.SSEEnabled: true`, khóa do AWS quản lý), chế độ `PAY_PER_REQUEST`, không có truy cập public; chỉ Lambda qua `LabRole` đọc ghi.
- API Gateway chỉ có endpoint HTTPS `https://<api-id>.execute-api.us-east-1.amazonaws.com/prod`. Stage `prod`, log group `/aws/lambda/idp-api` giữ log 14 ngày.
- URL tải file lên là presigned URL, hết hạn sau 900 giây; bucket tài liệu vẫn private, không mở public để tránh phải ký URL dài hạn.

## Secrets

Ứng dụng không có secret cần lưu: không có mật khẩu database (DynamoDB không dùng mật khẩu), không có API key bên thứ ba (Textract, S3, DynamoDB đều gọi bằng quyền của `LabRole`). Biến môi trường của Lambda chỉ có tên bảng, tên bucket, origin, ngưỡng và giới hạn kích thước, không phải thông tin bí mật. Vì vậy không dùng Secrets Manager hay Parameter Store; nếu sau này thêm dịch vụ cần khóa (ví dụ API key bên ngoài) thì mới tạo secret ở đó và cấp quyền đọc qua role.

## Việc còn lại

- Chạy thử `aws cloudformation validate-template` và deploy thật khi credential Learner Lab còn hạn, rồi chụp evidence (stack `CREATE_COMPLETE`, tag trên tài nguyên, bucket private, log group).
- Kiểm tra thực tế trên console rằng `idp-docs` vẫn private sau khi tạo bằng template và API trả CORS đúng origin web.
