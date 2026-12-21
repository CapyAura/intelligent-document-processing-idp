# Mẫu báo cáo tuần (dán vào ô "Nội dung" trên portal)

Tuần 1 đã nộp theo đúng khung này. Mỗi tuần copy khung, thay chỗ `<...>`. Bỏ mục nào không có việc cho tuần đó, đừng để lại tiêu đề trống.

Hạn nộp: 15:00 ngày ghi trong mốc của tuần (`docs/PROJECT-NOTES.md` mục 3).

---

## Nội dung báo cáo

Báo cáo tuần `<N>` (`<dd/mm>` - `<dd/mm>/<năm>`)

Đề tài: Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries (CLCO332779)
Sinh viên: Huỳnh Thuyên Nam - 24110109
Nhóm: Phạm Nguyễn Vương Quốc - 24110126
Repo: https://github.com/CapyAura/intelligent-document-processing-idp
Môi trường: AWS Academy Learner Lab, region us-east-1, dùng LabRole có sẵn

### 1. Mục tiêu tuần `<N>`

`<1 đoạn ngắn: tuần này theo kế hoạch phải xong cái gì, lấy từ cột Tuần <N> trong docs/TASKS.md>`

### 2. Việc đã hoàn thành

| # | Công việc | Kết quả | File / commit |
|---|---|---|---|
| 1 | `<việc>` | `<kết quả đo được: đã deploy gì, chạy ra gì, kiểm chứng thế nào>` | `<đường dẫn file, hash commit>` |
| 2 | ... | ... | ... |

Chỉ ghi việc đã xong và kiểm chứng được. Việc còn dở ghi vào mục kế hoạch tuần sau, không ghi vào bảng này.

### 3. Bằng chứng

Ảnh chụp màn hình AWS thật, có Account ID, Region và giờ, không crop hay chỉnh sửa. Lưu ở `evidence/w<N>/sv1/`.

- `01a-<tên>.png` - `<ảnh này chứng minh gì>`
- `01b-<tên>.png` - `<...>`
- ...

### 4. Giờ làm

| Công việc | Giờ |
|---|---|
| `<việc>` | `<số>` |
| **Tổng** | **`<tổng>`** |

`<Nếu có giờ làm ngoài phần trong bảng trên, ví dụ đọc tài liệu hoặc sửa hợp đồng API chung, thêm 1 câu ngay dưới bảng để giải thích; không có thì bỏ.>`

Tổng mỗi tuần phải từ 8 giờ trở lên.

### 5. Khai báo sử dụng AI

`<1 đoạn: dùng công cụ nào, ghi chi tiết prompt và phần sửa ở docs/ai-log/sv1.md của từng người. Ghi rõ phần nào AI làm, phần nào SV tự làm và kiểm chứng bằng gì. Khai báo thêm nếu văn bản báo cáo do AI soạn từ repo.>`

### 6. Kế hoạch tuần `<N+1>`

`<1 đoạn: tuần sau làm gì, chia ai làm gì.>`

`<Nếu kế hoạch có sơ đồ PNG thì ghi tên file đính kèm ở đây; chưa có thì bỏ dòng này.>`

---

## AI hỗ trợ

Mỗi công cụ một mục, theo đúng 5 trường của form portal (xem `docs/PROJECT-NOTES.md` mục 4). Prompt chép nguyên văn từ bảng AI log của tuần, không tóm tắt lại.

### `<Tên công cụ> - <SV1/SV2>`

- Công cụ AI: `<...>`
- Phiên bản / model: `<...>`
- Prompt đã dùng: `<prompt nguyên văn, hoặc các prompt chính nếu tuần có nhiều lượt, ghi rõ đủ trong docs/ai-log/sv*.md>`
- Nội dung AI tạo ra: `<file, đoạn nào>`
- Phần bạn đã sửa / hoàn thiện: `<sửa gì, kiểm chứng bằng gì>`
