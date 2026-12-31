Báo cáo tuần 4 (25/12/2026 - 01/01/2027)

Đề tài: Trích xuất dữ liệu giấy tờ hành chính bằng Amazon Textract Queries (CLCO332779)
Sinh viên: Huỳnh Thuyên Nam - 24110109
Nhóm: Phạm Nguyễn Vương Quốc - 24110126
Repo: https://github.com/CapyAura/intelligent-document-processing-idp
Môi trường: AWS Academy Learner Lab, region us-east-1, dùng LabRole có sẵn

### 1. Mục tiêu tuần 4

Tuần 4 nhóm đo hai feature Queries và FORMS trên cùng 30 mẫu, chốt số liệu chi phí và hoàn thiện báo cáo cuối kỳ. SV1 rà ground truth ≥30 mẫu, chốt research question và protocol trước khi đo (2h), đo Queries theo ground truth: coverage/độ đúng/confidence, latency và tải thử nhỏ (1.5h), chạy AnalyzeDocument FORMS trên cùng dữ liệu để so sánh (1.5h), hoàn thiện báo cáo kết quả, phương pháp, biểu đồ và phần triển khai/kiểm thử (4h), viết lỗi gặp và bài học dựa trên worklog thật (1h). SV2 tổng hợp Cost Explorer theo service/tag (1.5h), tính chi phí mỗi tài liệu và nêu phương án tối ưu (1.5h), viết phần bảo mật và chi phí của báo cáo (2.5h), dọn dẹp tài nguyên và lưu bằng chứng (1.5h), viết kịch bản và quay demo live ≤10 phút (3h).

### 2. Việc đã hoàn thành

| # | Công việc | Kết quả | File / commit |
|---|---|---|---|
| 1 | Rà ground truth, chốt research question và protocol benchmark | Research question: trên 30 mẫu tiếng Anh, 9 loại giấy tờ, so sánh Queries và FORMS về coverage, độ đúng, confidence và latency. `benchmark/align_ground_truth.py` đối chiếu ground truth trong `samples/` với `config/query-config.json`, xuất `benchmark/gt-aligned.csv` 320 dòng: 319 slot chấm được, loại 1 slot (`lease-agreement-01.pdf` / `lessee_address`); rà ra 31 nhóm (file, field) trùng tên gồm 62 slot ở 10 file, 3 loại, trong đó 1 nhóm trùng giá trị hoàn toàn. `benchmark/forms-key-map.csv` map 50 nhãn key FORMS sang 50 field. `docs/benchmark/protocol.md` đủ 13 mục: research question, mẫu, align, chuẩn hoá, phân loại và công thức, chấm Queries, chấm FORMS, confidence ngưỡng 80, latency, quy trình chạy, kịch bản lỗi, giới hạn, kết quả rà | `benchmark/align_ground_truth.py`, `benchmark/gt-aligned.csv`, `benchmark/alias-mapping.md`, `benchmark/forms-key-map.csv`, `docs/benchmark/protocol.md`; commit `416b4f0` |
| 2 | Đo Amazon Textract Queries trên 30 mẫu | Gọi SDK trực tiếp, 20 file sync (9 ảnh JPG, 11 PDF 1 trang) và 10 PDF nhiều trang gọi async với `Pages: ["*"]`; 86 lần gọi cho 30/30 file thành công. Chấm offline từ 30 raw JSON: accuracy 307/319 (96.2%), coverage 313/319 (98.1%), 6 slot sai, 6 slot trống; confidence mean 96.08 (n = 313), median 99.00, min 51.00; 1/6 slot sai có confidence từ ngưỡng 80 và 8/307 slot đúng có confidence dưới 80. Latency sync mean 2.69 s, async mean 7.97 s. 6 kịch bản lỗi gồm 16 lần gọi, trong đó bảng misfire giữ 8 lượt của lần chạy đầu khi script gửi 0 query; vòng tải thử 5 request song song trả 5/5 OK, 0 lỗi, 0 throttle | `benchmark/run_queries.py`, `benchmark/queries_extract.py`, `benchmark/score.py`, `benchmark/test_score.py`, `benchmark/test_plan.py`, `benchmark/results/queries-*`, `docs/benchmark/results-queries.md`; commit `72f7efd`, `ebc873f`, `53eff32`, `c8876dd`, `689aed7` |
| 3 | Đo AnalyzeDocument FORMS trên cùng 30 mẫu và so sánh với Queries | Gửi `FeatureTypes = ["FORMS"]`, không gửi `QueriesConfig`; 20 file sync, 10 file async, 70 lần gọi, 30/30 file thành công, 0 file lỗi. Chấm offline: accuracy 319/319 (100.0%), coverage 319/319, 0 sai, 0 trống; 319 cặp ghép exact, 0 cặp ghép theo thứ tự, 0 extra pair, 0 lỗi cấu trúc KEY/VALUE. 120 cặp unmapped (118 key ngoài 50 nhãn gồm 31 key chuẩn hoá khác nhau, 2 key `REASON` thuộc `field_not_in_doc_type` của transfer-request) để bảng riêng, không vào accuracy/coverage; 319 + 120 = 439 cặp đúng bằng số cặp KEY-VALUE trong 30 raw. Schema Confidence mục 7.5 đạt trên cả 90 nhóm (file, loại block): 439 block KEY, 439 block VALUE, 2735 block WORD có Confidence dạng số trong 0 đến 100, không thiếu block. pair_confidence mean 94.81, median 95.05, min 80.00, không slot nào dưới ngưỡng 80. Latency sync mean 2.77 s, async mean 5.81 s. 33 test mới, 58 test pass trên `test_forms.py`, `test_score.py`, `test_plan.py` | `benchmark/forms_extract.py`, `benchmark/forms_score.py`, `benchmark/run_forms.py`, `benchmark/test_forms.py`, `benchmark/forms-pairs.csv`, `benchmark/results/forms-*`, `docs/benchmark/results-forms.md`; commit `954959c` |
| 4 | Hoàn thiện biểu đồ, phần triển khai/kiểm thử của báo cáo cuối kỳ | `benchmark/make_charts.py` đọc `queries-slots.csv`, `forms-slots.csv`, `queries-timing.csv`, `forms-timing.csv` và sinh 6 biểu đồ PNG: accuracy/coverage tổng, accuracy theo loại tài liệu, phân bố confidence với ngưỡng 80, latency theo đường gọi, latency async từng file, accuracy theo định dạng và trang ground truth. Số trên biểu đồ tính từ CSV, không gõ tay; `benchmark/test_charts.py` có 18 test, chạy pass. Báo cáo cuối kỳ gom vào `docs/final-report/final-report.md`, 12 mục: giới thiệu, kiến trúc, triển khai, bảo mật, phương pháp benchmark, kết quả Queries và FORMS, kiểm thử và monitoring, chi phí, lỗi gặp và bài học (viết ở Task 5), đóng góp nhóm và khai AI, tài liệu tham khảo, hướng phát triển; chèn 6 biểu đồ ở mục 5 đến 7. Số liệu trong báo cáo được đối chiếu lại với `gt-aligned.csv`, `config/query-config.json`, các file `benchmark/results/*.csv`, raw JSON và `evidence/w4/sv2/costs.csv`; các chỗ lệch đã sửa (số slot `casefold` và `exact_case`, số nhóm trùng tên, tên field và alias ở bảng 12 slot lệch, tổng giờ sync hai feature, thời gian chạy test). Lần chạy test sau khi gom: `81 passed, 3 subtests passed in 2.98s` cho 5 file test Python, 2 bộ test Node của `src/web/` vẫn pass | `benchmark/make_charts.py`, `benchmark/test_charts.py`, `docs/final-report/figures/fig1-overall.png` đến `fig6-format-page.png`, `docs/final-report/final-report.md`, `docs/reports/sv1-tuan-4.md`, `docs/worklog/sv1-tuan-4.md`; chưa commit |
| 5 | SV2: Cost Explorer, chi phí mỗi tài liệu, Cost Allocation Tags | Cost Explorer kỳ 04/12 đến 29/12/2026, region us-east-1: tổng 0.2508279368 USD, Textract 0.205 USD (81.73%), CloudWatch 0.04530364 USD (18.06%); file `costs.csv` tải từ Cost Explorer, không cộng trùng dòng Service total và dòng ngày 2026-12-04. Scan bảng `idp-documents` với `status = DONE` trả `Count = 6`, `ScannedCount = 9`; chi phí mỗi tài liệu 0.2508279368 / 6 = 0.0418046561 USD, báo cáo ghi rõ đây là chi phí theo Region lọc, chưa xác minh là chi phí riêng của IDP. Cost Allocation Tags trả Access denied vì tài khoản là payer account, 0 tag | `evidence/w4/sv2/01-cost-explorer-by-service.jpg` đến `04-cost-allocation-tags-access-denied.jpg`, `evidence/w4/sv2/costs.csv`, `docs/worklog/sv2-tuan-4.md`; commit `d25105d`, `c4a4110`, `7e42b08` |
| 6 | SV2: Security Review và báo cáo bảo mật, chi phí | `docs/reports/sv2-tuan-4.md` gom Security Review tuần 3 (`evidence/w3/sv2/`), số liệu chi phí ở mục trên và các giới hạn: API Gateway `AuthorizationType: NONE` không có authorizer, `iam:GetPolicy` bị explicit deny nên chưa kết luận được Least Privilege, `PRESIGN_EXPIRES = 900` khác profile 5 phút trong `docs/TASKS.md`. Worklog tuần 4 của SV2 là bản tạm thời, giờ và tổng để trống chờ tổng kết | `docs/reports/sv2-tuan-4.md`, `docs/worklog/sv2-tuan-4.md`; commit `7e42b08` |
| 7 | Viết mục 9 Lỗi gặp và bài học của báo cáo cuối kỳ từ worklog thật | Mục 9 gom 30 dòng lỗi và giới hạn từ cột lỗi của 6 worklog tuần 2 đến tuần 4 (SV1 và SV2) vào 5 bảng: môi trường và công cụ (5), credential và quyền Learner Lab (4), hành vi dịch vụ AWS (11), benchmark tuần 4 (7), quy trình nhóm (3). Mỗi dòng ghi nguyên nhân, cách xử lý, bài học và nguồn (file worklog, commit khi có); mục 9.6 tổng 5 bài học chung. Không thêm lỗi cho đủ số; các giới hạn không sửa được do Learner Lab (`iam:GetPolicy`, Cost Allocation Tags, `PRESIGN_EXPIRES`, lệnh README chưa chạy lại) ghi là giới hạn. Repo không có worklog tuần 1 nên mục 9 không có lỗi tuần 1. Đối chiếu lại từng dòng với worklog, commit và code (`handler.py`, `infra/cleanup.sh`). Bảng giờ mục 10.1 của báo cáo cập nhật tuần 4 SV1 lên 10.0 giờ, tổng 33.0 | `docs/final-report/final-report.md` mục 9 và 10.1, `docs/reports/sv1-tuan-4.md`, `docs/worklog/sv1-tuan-4.md`; chưa commit |

### 3. Bằng chứng

Dữ liệu đo của SV1, lưu trong repo:

- `benchmark/gt-aligned.csv` - 320 dòng ground truth đã đối chiếu với `config/query-config.json`, gồm cột `comparison_mode` và trạng thái chấm được
- `benchmark/forms-key-map.csv` - 50 nhãn key FORMS map sang 50 field
- `docs/benchmark/protocol.md` - protocol chốt trước khi đo, 13 mục
- `evidence/w4/sv1/raw/queries/` - 30 file raw JSON của lượt đo Queries; bản gốc trên S3 ở `s3://idp-docs-382009256711/benchmark/raw/queries/`
- `evidence/w4/sv1/raw/forms/` - 30 file raw JSON của lượt đo FORMS; bản gốc trên S3 ở `s3://idp-docs-382009256711/benchmark/raw/forms/`
- `evidence/w4/sv1/error-inputs/` - 5 file đầu vào kịch bản lỗi: `empty-file.pdf`, `fake-document.pdf`, `not-a-document.txt`, `synthetic-1page.pdf`, `synthetic-2page.pdf`
- `benchmark/results/queries-slots.csv` - 320 dòng chấm từng slot Queries; `benchmark/results/queries-timing.csv` - latency của 30 file
- `benchmark/results/queries-excluded.csv`, `queries-error-scenarios.csv`, `queries-error-scenarios-misfire.csv` - slot loại và kết quả 6 kịch bản lỗi
- `benchmark/results/queries-load-test.csv`, `queries-load-test-summary.json` - vòng tải thử 5 request song song
- `benchmark/results/queries-summary.md`, `docs/benchmark/results-queries.md` - số liệu Queries sinh từ CSV và bài phân tích
- `benchmark/forms-pairs.csv` - 319 cặp KEY-VALUE đã ghép với slot
- `benchmark/results/forms-slots.csv`, `forms-timing.csv`, `forms-excluded.csv` - chấm từng slot, latency 30 file, slot loại
- `benchmark/results/forms-unmapped-keys.csv`, `forms-extra-pairs.csv`, `forms-structural-errors.csv` - 120 cặp unmapped, cặp thừa và lỗi cấu trúc KEY/VALUE
- `benchmark/results/forms-first5-check.csv`, `forms-confidence-schema.csv`, `forms-confidence-evidence.csv` - kiểm tra 5 cặp đầu mỗi file (mục 7.1), schema Confidence (mục 7.5) và bằng chứng confidence từng slot
- `benchmark/results/forms-summary.md`, `docs/benchmark/results-forms.md` - số liệu FORMS sinh từ CSV và bài so sánh với Queries
- `docs/final-report/figures/fig1-overall.png` đến `fig6-format-page.png` - 6 biểu đồ sinh từ CSV kết quả, tạo bởi `benchmark/make_charts.py`
- `docs/final-report/final-report.md` - báo cáo cuối kỳ 12 mục, chèn 6 biểu đồ; mục 9 lỗi gặp và bài học viết từ 6 worklog tuần 2 đến tuần 4

Các lượt đo SV1 chạy qua SDK trong terminal và giữ raw JSON, CSV, summary thay cho ảnh chụp màn hình AWS. Hai feature đo ở hai ngày khác nhau (30/12/2026 và 31/12/2026) và hai mốc thời gian này ghi trong bảng latency.

Ảnh và CSV của SV2, lưu ở `evidence/w4/sv2/`:

- `01-cost-explorer-by-service.jpg` - Cost Explorer theo service và region
- `02-dynamodb-processed-documents.jpg` - kết quả đếm item DONE; cần bảo đảm ảnh cuối cùng hiển thị điều kiện lọc và `Count = 6`
- `03-cost-per-document-calculation.jpg` - phép tính Cost per Document
- `04-cost-allocation-tags-access-denied.jpg` - Billing báo Access denied ở Cost Allocation Tags
- `costs.csv` - file CSV tải từ Cost Explorer, tổng 0.2508279368 USD

### 4. Giờ làm

| Công việc | Giờ |
|---|---|
| Chốt research question và protocol đo (28/12) | 0.5 |
| Viết `benchmark/align_ground_truth.py`, xuất `benchmark/gt-aligned.csv` (28/12) | 0.5 |
| Rà kết quả align ground truth (28/12) | 0.25 |
| Dựng `benchmark/forms-key-map.csv` (28/12) | 0.25 |
| Viết `docs/benchmark/protocol.md` (28/12) | 0.5 |
| Đo Textract Queries 30 mẫu, kịch bản lỗi, tải thử nhỏ (30/12) | 1.5 |
| Đo Textract FORMS 30 mẫu, so sánh với Queries (31/12) | 1.5 |
| Hoàn thiện báo cáo, biểu đồ và phần triển khai/kiểm thử (31/12) | 4.0 |
| Viết lỗi gặp và bài học (31/12) | 1.0 |
| **Tổng** | **10.0** |

Bảng giờ SV1 lấy theo `docs/worklog/sv1-tuan-4.md`. Worklog ghi giờ theo ước lượng kế hoạch trong `docs/TASKS.md` (task 1: 2 giờ, task 2: 1.5 giờ, task 3: 1.5 giờ, task 4: 4 giờ, task 5: 1 giờ), đủ 10.0/10 giờ.

SV2, lấy theo `docs/worklog/sv2-tuan-4.md`:

| Công việc | Giờ |
|---|---|
| Cost Explorer, Cost per Document, Cost Allocation Tags (29/12) | Chưa tổng kết |
| Security Review và `docs/reports/sv2-tuan-4.md` (31/12) | Chưa tổng kết |
| Demo script và recording | Chưa thực hiện |
| Cleanup AWS | Chưa thực hiện |
| **Tổng** | **Sẽ cập nhật sau** |

Worklog tuần 4 của SV2 là bản tạm thời, ghi rõ không dùng giờ kế hoạch trong `docs/TASKS.md` thay cho giờ thực tế và sẽ cập nhật sau khi hoàn thành demo và cleanup AWS.

### 5. Khai báo sử dụng AI

Tuần 4 SV1 dùng Claude Code (VS Code). `docs/ai-log/sv1.md` mục Tuần 4 hiện có 2 dòng ngày 28/12/2026 ghi prompt nguyên văn về ba lưu ý của GVHD, phần AI tạo ra và cột "Đã sửa gì" SV1 tự điền (commit `656df4c`). Các prompt task 2, task 3, task 4 và task 5 SV1 yêu cầu không ghi vào AI log trong repo, nên mục Tuần 4 không có thêm dòng cho ngày 30/12 và 31/12; khi nộp, SV1 khai đủ prompt, công cụ, phiên bản và nội dung AI tạo ra cho bốn task này trong form khai báo trên portal theo mẫu `docs/templates/weekly-report.md`. AI soạn `benchmark/align_ground_truth.py`, `benchmark/forms-key-map.csv`, `docs/benchmark/protocol.md`, bộ công cụ đo Queries và FORMS (`benchmark/aws_common.py`, `bench_plan.py`, `error_scenarios.py`, `load_test.py`, `queries_extract.py`, `run_queries.py`, `score.py`, `forms_extract.py`, `forms_score.py`, `run_forms.py`, `test_plan.py`, `test_score.py`, `test_forms.py`), `docs/benchmark/results-queries.md`, `docs/benchmark/results-forms.md`, `benchmark/make_charts.py`, `benchmark/test_charts.py`, 6 biểu đồ, bản thảo `docs/final-report/final-report.md` (mục 1 đến 8 và 10 đến 12), mục 9 lỗi gặp và bài học, và báo cáo này. SV1 tự chạy các lượt đo trên AWS, cập nhật credentials Learner Lab, chạy chấm điểm, xử lý lần dừng exit 2 ở mục 7.1 bằng `--ack-first5-warnings`, đối chiếu số liệu với CSV và push commit. Văn bản báo cáo này do AI soạn từ repo theo `docs/templates/weekly-report.md`; SV1 đọc lại, đối chiếu worklog, evidence và commit trước khi nộp.

SV2 khai ChatGPT (GPT-6) trong `docs/ai-log/sv2.md` mục Tuần 4 cho 2 việc ngày 29/12: hướng dẫn thống kê tài liệu `status = DONE` từ DynamoDB để tính Cost per Document, và hướng dẫn tải CSV từ Cost Explorer; cột commit của hai dòng ghi `d25105d`. Mục Tuần 4 của `docs/ai-log/sv2.md` vẫn còn dòng ghi chú "Chưa điền" ở đầu và chưa có dòng cho việc viết báo cáo bảo mật, chi phí ngày 31/12, chờ SV2 điền.

### 6. Việc còn lại trước khi nộp

Task 5 của SV1 (1 giờ) đã xong nên tuần 4 của SV1 đủ 10.0 giờ. Báo cáo cuối kỳ đã gom vào `docs/final-report/final-report.md` ngày 31/12/2026, đủ 12 mục, 6 biểu đồ, số liệu đối chiếu với CSV; mục 9 viết từ 6 worklog tuần 2 đến tuần 4, không có lỗi tuần 1 vì repo không có worklog tuần 1. Còn xuất PDF/DOCX 15 đến 30 trang, điền mã đề tài vào ô Project No đang để `P___ (chưa điền)` khi có.

SV2 còn lại: xác nhận ảnh `evidence/w4/sv2/02-dynamodb-processed-documents.jpg` thể hiện điều kiện lọc và `Count = 6`, viết kịch bản và quay demo live ≤10 phút có cả hai người tham gia, cleanup tài nguyên sau demo và lưu bằng chứng, tổng kết giờ thực tế trong `docs/worklog/sv2-tuan-4.md`, điền nốt mục Tuần 4 trong `docs/ai-log/sv2.md`.

Đối chiếu gói nộp ở mục 6 của `docs/PROJECT-NOTES.md`: còn thiếu video demo, bằng chứng cleanup, bảng giờ SV2 và bản PDF/DOCX.
