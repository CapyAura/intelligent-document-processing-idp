# Worklog tuần 3 - SV1

- Sinh viên: Huỳnh Thuyên Nam - 24110109
- Tuần 3: 18/12/2026 - 25/12/2026
- Phạm vi: IaC CloudFormation, tag, cleanup, README deploy, rà soát bảo mật

Giờ ghi theo ước lượng kế hoạch trong `docs/TASKS.md`; phần deploy thật, kiểm tra trên AWS và chụp evidence làm tiếp khi credential Learner Lab còn hạn.

| Ngày | Việc đã làm | Giờ | Dịch vụ / tài nguyên | Bằng chứng | Lỗi gặp và cách sửa |
|------|-------------|-----|----------------------|------------|---------------------|
| 21/12/2026 | Viết `infra/template.yaml` bằng CloudFormation YAML thuần: 2 bucket S3 (bucket docs private, Block Public Access, versioning, SSE-S3, CORS cho origin web; bucket web static website + policy chỉ `s3:GetObject`), bảng `idp-documents` (PK `docId`, PAY_PER_REQUEST, SSE), Lambda `idp-api` (Python 3.12, LabRole, timeout 29s, 256MB, biến môi trường), REST API Gateway 3 route + Lambda proxy + OPTIONS MOCK + stage `prod` + invoke permission, log group giữ 14 ngày; thêm tham số `NameSuffix` để deploy thử không trùng tài nguyên đang có | 4.0 | S3, DynamoDB, Lambda, API Gateway, CloudWatch Logs, CloudFormation | `infra/template.yaml`, commit `17ce907` | Máy không có `cfn-lint` và `sam` CLI nên chọn CloudFormation thuần, kiểm YAML bằng PyYAML (19 resource, 6 method, tham chiếu `!Ref`/`!Sub` hợp lệ). Chưa deploy thật được vì credential AWS CLI hết hạn (`ExpiredToken`) |
| 21/12/2026 | Thêm tag `Project`/`Owner` vào template qua tham số `ProjectTag`/`OwnerTag` (mặc định `idp-textract`/`nam`) cho 7 tài nguyên hỗ trợ tag: 2 bucket S3, bảng DynamoDB, log group, Lambda, REST API, stage `prod` | 1.0 | S3, DynamoDB, Lambda, API Gateway, CloudWatch Logs | commit `5e22d37` | Resource con của API Gateway (`Resource`, `Method`, `Deployment`) và `Lambda::Permission` không nhận tag trong CloudFormation; đã ghi rõ khi rà soát |
| 21/12/2026 | Viết `infra/cleanup.sh`: làm rỗng 2 bucket (xoá cả version cũ và delete marker theo từng `VersionId`), `delete-stack --wait`, xoá bucket artifact, in bảng kiểm tra tài nguyên còn lại; thêm `.gitattributes` ép LF cho `*.sh` | 1.0 | S3, CloudFormation, DynamoDB, Lambda, CloudWatch Logs, API Gateway | `infra/cleanup.sh`, commit `6bb25d9` | `aws s3 rm --recursive` không xoá version cũ trong bucket bật versioning: chuyển sang `list-object-versions` + `delete-objects` lặp tới khi hết. Kiểm cú pháp bằng `bash -n` |
| 21/12/2026 | Điền mục Deploy và Cleanup vào README: điều kiện, build `handler.zip`, tạo bucket artifact, `cloudformation package` + `deploy`, upload web, lệnh kiểm tra CORS và `POST /documents`, lệnh cleanup và cách kiểm tra | 2.0 | CloudFormation, S3, API Gateway, tài liệu | `README.md`, commit `f61b6c2` | Các lệnh deploy trong README chưa chạy lại thật do credential hết hạn |
| 21/12/2026 | Ghi chú rà soát bảo mật: LabRole và giới hạn least privilege, bucket docs private/BPA/SSE-S3, bucket web chỉ `GetObject`, DynamoDB SSE, HTTPS qua API Gateway, không hard-code credential, không có secret ứng dụng nên không dùng Secrets Manager/Parameter Store | 1.0 | IAM LabRole, S3, DynamoDB, API Gateway | `docs/security-tuan-3.md`, commit `c2457d2` | Không |
| 21/12/2026 | Ghi AI log, worklog tuần 3; pull rebase với commit dashboard/alarm tuần 3 của SV2 | 0.5 | Git, tài liệu | `docs/ai-log/sv1.md`, file này | Pull rebase báo unstaged changes: commit tài liệu tuần 2 còn treo trước rồi rebase |

**Tổng: 9.5 giờ**
