# Worklog tuần 4 - SV1

- Sinh viên: Huỳnh Thuyên Nam - 24110109
- Tuần 4: 25/12/2026 - 01/01/2027
- Phạm vi: rà ground truth, chốt research question và protocol benchmark Queries so với FORMS

Giờ ghi theo ước lượng kế hoạch trong `docs/TASKS.md` (task 1: 2 giờ).

| Ngày | Việc đã làm | Giờ | Dịch vụ / tài nguyên | Bằng chứng | Lỗi gặp và cách sửa |
|------|-------------|-----|----------------------|------------|---------------------|
| 28/12/2026 | Chốt research question (30 mẫu tiếng Anh, 9 loại, Queries so với FORMS về coverage, độ đúng, confidence, latency) và protocol đo: mẫu số 320 slot, loại 1 slot không chấm được, chia sync/async theo số trang, chuẩn hoá và comparison_mode theo field, confidence ngưỡng 80 chỉ để kiểm tra sơ bộ | 0.5 | Tài liệu, Python (đọc config, samples) | `docs/benchmark/protocol.md` mục 1-2, 8-9 | Bản protocol đầu chưa tách mode so sánh theo field và chưa tính confidence FORMS; rà lại theo góp ý GVHD rồi viết bản chốt |
| 28/12/2026 | Viết `benchmark/align_ground_truth.py`: đọc GT trong `samples/`, đối chiếu số lượng và thứ tự alias với `config/query-config.json`, xuất `benchmark/gt-aligned.csv` (320 dòng) và `benchmark/alias-mapping.md`; thêm `--self-check` để kiểm tra đổi chỗ field thì báo lỗi | 0.5 | Python, Git | `benchmark/align_ground_truth.py`, `benchmark/gt-aligned.csv`, `benchmark/alias-mapping.md` | Script dừng vì thiếu `delivery_address` trong `CASEFOLD_FIELDS`; thêm field vào danh sách khai báo mode rồi chạy lại. In tiếng Việt bị lỗi mã hoá cp1258 trên Windows; đặt `sys.stdout.reconfigure(encoding="utf-8")` trong script |
| 28/12/2026 | Rà kết quả align: 31 nhóm (file, field) trùng tên, 62 slot, 10 file, 3 loại; 1 nhóm trùng giá trị hoàn toàn (`service-contract-02.pdf` / `company_name`); không có cặp GT nào chỉ khác hoa/thường hoặc khoảng trắng; 1 slot không chấm được (`lease-agreement-01.pdf` / `lessee_address`) | 0.25 | Tài liệu, Python | `benchmark/alias-mapping.md`, `benchmark/gt-aligned.csv` | Không |
| 28/12/2026 | Dựng `benchmark/forms-key-map.csv`: 50 nhãn key FORMS thô từ `samples/make_samples.py` sang 50 field, 1:1; ghi cách chuẩn hoá key (NFKC, trim, gộp khoảng trắng, bỏ dấu `:` cuối, lowercase). Đối chiếu 2 raw tuần 2 với GT và phát hiện query async không gửi `Pages` nên chỉ chấm trang 1 | 0.25 | Python, tài liệu | `benchmark/forms-key-map.csv`, mục 6 protocol | Raw `employment-contract-01.pdf` có đủ 18/18 giá trị GT trong text nhưng chỉ 13/18 query trả lời; kiểm tài liệu AWS `Query.Pages` thấy mặc định trang 1, ghi `Pages: ["*"]` cho PDF nhiều trang trong protocol |
| 28/12/2026 | Viết `docs/benchmark/protocol.md` đủ 13 mục (research question, mẫu, align, chuẩn hoá, phân loại và công thức, chấm Queries, chấm FORMS, confidence, latency, quy trình chạy, kịch bản lỗi, giới hạn, kết quả rà) | 0.5 | Tài liệu, Git | `docs/benchmark/protocol.md` | Không |

**Tổng: 2.0 giờ**
