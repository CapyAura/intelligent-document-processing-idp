# Textract Queries cho giấy tờ hành chính

Đồ án môn Điện toán đám mây (CLCO332779), nhóm 2 người, 4 tuần.

| | |
|---|---|
| SV1 | Huỳnh Thuyên Nam - 24110109 |
| SV2 | Phạm Nguyễn Vương Quốc - 24110126 |
| Project No | P\_\_\_ |
| Region | us-east-1 |

Dùng đúng tên và MSSV trong bảng này cho thư mục nộp `P<ProjectNo>_24110109_24110126` và cho tag `Owner` của tài nguyên. Project No còn trống, chốt với giảng viên rồi điền.

## Đọc trước khi làm

| File | Nội dung |
|---|---|
| [docs/PROJECT-NOTES.md](docs/PROJECT-NOTES.md) | Đề tài, giới hạn Learner Lab, deadline, thang điểm, bẫy kỹ thuật của Textract |
| [docs/ONBOARDING.md](docs/ONBOARDING.md) | Người mới bắt đầu từ đâu, ai sở hữu file nào, luật git |
| [docs/TASKS.md](docs/TASKS.md) | Task từng tuần cho từng người, kèm điều kiện "xong" |

Tài liệu gốc của môn nằm trong `docs/reference/`.

## Cấu trúc repo dự kiến

Đây là cấu trúc đích; các thư mục/code ghi theo tuần chưa được tạo trong bản khung hiện tại. Xem [đánh giá sẵn sàng và cổng trước triển khai](docs/PROJECT-NOTES.md#72-cổng-sẵn-sàng-trước-khi-triển-khai-đầy-đủ).

```
.
├── README.md
├── docs/
│   ├── PROJECT-NOTES.md        đề tài, luật lab, deadline, thang điểm
│   ├── ONBOARDING.md           hướng dẫn cho người thứ hai
│   ├── TASKS.md                chia việc 4 tuần
│   ├── textract-notes.md       (tuần 1) ghi chú Textract Queries
│   ├── ai-log/sv1.md, sv2.md   khai báo sử dụng AI
│   ├── architecture/           (tuần 1) diagram
│   └── reference/              tài liệu môn học
├── samples/                    (tuần 1) 30 biểu mẫu mô phỏng tiếng Anh + ground-truth.csv
├── config/                     (tuần 1) query-config.json + check_query_config.py
├── src/lambda/                 code Textract và API
├── src/web/                    giao diện tĩnh
├── infra/                      (tuần 3) CloudFormation hoặc SAM
└── evidence/w<N>/sv1, sv2/     ảnh chụp theo tuần, tách theo người
```

Các thư mục có ghi tuần do người phụ trách tạo lúc làm tới. Không tạo sẵn thư mục rỗng.

## Deploy

Chưa có. Điền vào đây ở tuần 3, sau khi template CloudFormation hoặc SAM xong: điều kiện cần, lệnh deploy, cách kiểm tra.

## Cleanup

Chưa có. Điền vào đây ở tuần 3: lệnh xoá tài nguyên, cách kiểm tra không còn gì tính tiền.
