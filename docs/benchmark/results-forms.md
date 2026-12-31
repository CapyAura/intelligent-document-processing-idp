# Kết quả đo Textract FORMS tuần 4 (Task 3)

320 slot cấu hình, 1 excluded, 319 chấm được

Phép đo chạy ngày 31/12/2026, region us-east-1, tài khoản 382009256711, gọi thẳng SDK AnalyzeDocument và StartDocumentAnalysis bằng LabRole, không qua API Gateway hay Lambda. 30 file mẫu trong `samples/` nằm ở `s3://idp-docs-382009256711/benchmark/inputs/forms/` (30 object, 3,704,656 byte). Raw của 30 file nằm ở `evidence/w4/sv1/raw/forms/` (30 file JSON, 2,834,446 byte) và `s3://idp-docs-382009256711/benchmark/raw/forms/` (30 object, 2,834,446 byte). Lượt đo bắt đầu lúc 2026-12-31T07:06:35.631Z và file cuối xong lúc 07:09:06.897Z. Số trong bài khớp với `benchmark/results/forms-summary.md`, chấm lại từ raw lúc 2026-12-31T07:13:25.484Z.

## Metric và công thức

Mẫu số là 319 slot chấm được, lấy từ `benchmark/gt-aligned.csv`. Mỗi slot là một cặp (file, alias) trong ground truth.

- Accuracy = đúng / 319
- Coverage = đã trả lời / 319. Với FORMS, đã trả lời là slot chấm được có cặp KEY-VALUE map tới đúng field và value không rỗng sau chuẩn hoá (mục 7.4 của protocol)
- Đúng/đã trả lời = đúng / (đúng + sai); nhóm trả lời 0 slot ghi "-"
- Trống là slot không có cặp KEY-VALUE nào sau bước ghép mục 7.3, hoặc value rỗng sau chuẩn hoá. Không có điểm một phần
- pair_confidence = min(key_confidence, value_confidence), với key_confidence và value_confidence là Confidence của block KEY và block VALUE (mục 7.5)

Cặp KEY-VALUE lấy từ block `KEY_VALUE_SET` trong raw FORMS. KEY nối sang VALUE qua quan hệ `VALUE`, text của mỗi bên ghép từ các block `WORD` con theo quan hệ `CHILD`. Key được chuẩn hoá NFKC, trim, gộp khoảng trắng, bỏ dấu `:` ở cuối rồi lowercase; value giữ nguyên dấu `:` và chỉ chuẩn hoá NFKC, trim, gộp khoảng trắng. Key chuẩn hoá đối chiếu 1:1 với 50 nhãn trong `benchmark/forms-key-map.csv`. Key không có trong bảng ghi vào `unmapped_keys` với lý do `key_not_in_map`; key map tới field không thuộc loại tài liệu ghi lý do `field_not_in_doc_type`. Cả hai nhóm không bao giờ được tính đúng, không gán đoán theo tên gần giống, và không vào tử/mẫu accuracy/coverage. Cặp KEY-VALUE không map tới slot nào ghi vào `extra_pairs`. KEY không có VALUE và VALUE không có KEY ghi vào bảng lỗi cấu trúc, cũng không vào tử/mẫu.

Chuẩn hoá NFKC, trim, gộp khoảng trắng giống Task 2. Khi so khớp, 166 slot (25 field) dùng casefold và 153 slot (25 field) dùng exact_case. Slot `lease-agreement-01.pdf` / `lessee_address` (lần 2) là excluded: GT chỉ có một dòng address của lessor và mẫu không có dòng địa chỉ lessee, nên slot này không nằm trong correct, wrong, blank hay 319. Phần trăm ghi 1 chữ số thập phân và luôn kèm tử/mẫu.

## Tổng quan

Accuracy 319/319 (100.0%). Coverage 319/319 (100.0%). Đúng trên đã trả lời 319/319 (100.0%). Phân loại: Đúng 319, Sai 0, Trống 0. Cả 30 file chạy xong, không file nào lỗi, không retry.

Cùng 30 file mẫu và cùng ground truth `benchmark/gt-aligned.csv` với Task 2. Queries đo ngày 30/12/2026, FORMS đo ngày 31/12/2026; thời điểm đo ghi ở mục Latency. Cột Queries trong bảng dưới tính lại từ `benchmark/results/queries-slots.csv` và `benchmark/results/queries-timing.csv`.

| Chỉ số | Công thức | Queries | FORMS |
|---|---|---|---|
| Slot chấm được | Số slot scorable của gt-aligned | 319 | 319 |
| Đúng | Số slot nhãn correct | 307 | 319 |
| Sai | Số slot nhãn wrong | 6 | 0 |
| Trống | Số slot nhãn blank | 6 | 0 |
| Đã trả lời | Đúng + Sai | 313 | 319 |
| Accuracy | Đúng / Slot chấm được | 307/319 (96.2%) | 319/319 (100.0%) |
| Coverage | Đã trả lời / Slot chấm được | 313/319 (98.1%) | 319/319 (100.0%) |
| Đúng/đã trả lời | Đúng / (Đúng + Sai) | 307/313 (98.1%) | 319/319 (100.0%) |
| n (slot có confidence) | Số slot Đúng hoặc Sai có confidence khác null | 313 | 319 |
| Slot đã trả lời nhưng thiếu confidence | Số slot Đúng hoặc Sai có confidence null | 0 | 0 |
| Mean confidence nhóm Đúng | Tổng confidence các câu Đúng / số câu Đúng đã trả lời | 96.64 (n = 307) | 94.81 (n = 319) |
| Median confidence nhóm Đúng | Trung vị confidence các câu Đúng | 99.00 (n = 307) | 95.05 (n = 319) |
| Mean confidence nhóm Sai | Tổng confidence các câu Sai / số câu Sai đã trả lời | 67.33 (n = 6) | - (n = 0) |
| Median confidence nhóm Sai | Trung vị confidence các câu Sai | 61.00 (n = 6) | - (n = 0) |
| false_high_rate (Sai có confidence ≥ 80 / tổng Sai đã trả lời) | Số câu Sai có confidence ≥ 80 / tổng số câu Sai đã trả lời | 1/6 (16.7%) | 0/0 (-) |
| missed_low_rate (Đúng có confidence < 80 / tổng Đúng đã trả lời) | Số câu Đúng có confidence < 80 / tổng số câu Đúng đã trả lời | 8/307 (2.6%) | 0/319 (0.0%) |
| Latency sync, mean (s) | Trung bình latency các file sync có số đo; đo bằng time.perf_counter() quanh lời gọi API | 2.69 (n = 20) | 2.77 (n = 20) |
| Latency sync, median (s) | Trung vị latency các file sync | 2.59 (n = 20) | 2.86 (n = 20) |
| Latency async, mean (s) | Trung bình latency các file async có số đo; gồm StartDocumentAnalysis, poll và mọi trang NextToken | 7.97 (n = 10) | 5.81 (n = 10) |
| Latency async, median (s) | Trung vị latency các file async | 5.57 (n = 10) | 5.46 (n = 10) |

FORMS trả lời đủ 319 slot, nên phần chênh accuracy và coverage so với Queries đến từ 12 slot Queries chấm Sai hoặc Trống. Sáu slot sai của Queries là `salary_payment_date` ×3, `rent_payment_date` ×2 và `seller_address` của `sale-contract-01.pdf`; sáu slot trống là `full_name` ×3 ở payment-request và `start_date` ×3 ở transfer-request. FORMS đúng cả 12 slot này.

FORMS không có slot Sai nên mean và median nhóm Sai, false_high_rate không có mẫu số và ghi "-". Confidence FORMS thấp hơn Queries ở nhóm Đúng (mean 94.81 so với 96.64, median 95.05 so với 99.00) và dải confidence hẹp hơn: FORMS từ 80.00 đến 95.67, Queries từ 51.00 đến 100.00. Lý do nằm ở cách tính: FORMS lấy min(Confidence block KEY, Confidence block VALUE), còn Queries lấy Confidence của QUERY_RESULT. Hai thang đo này không cùng nguồn nên so sánh mean chỉ để mô tả, không kết luận feature nào chắc chắn hơn từ con số confidence. Trong 439 cặp KEY-VALUE của 30 raw, key_confidence bằng value_confidence ở cả 439 cặp.

## Phân tích 12 slot Queries sai hoặc trống

| File | Field | Queries | Confidence Queries | FORMS trả về | pair_confidence |
|---|---|---|---|---|---|
| employment-contract-01.pdf | salary_payment_date | Sai (còn "Day 4") | 62.0 | Day 4 of each month | 95.19 |
| employment-contract-02.pdf | salary_payment_date | Sai (còn "Day 6") | 60.0 | Day 6 of each month | 95.26 |
| employment-contract-03.pdf | salary_payment_date | Sai (còn "Day 6") | 60.0 | Day 6 of each month | 95.25 |
| lease-agreement-01.pdf | rent_payment_date | Sai (còn "Day 5") | 74.0 | Day 5 of each month | 94.26 |
| lease-agreement-04.pdf | rent_payment_date | Sai (còn "Day 3") | 54.0 | Day 3 of each month | 95.14 |
| sale-contract-01.pdf | address | Sai (địa chỉ giao hàng) | 94.0 | 389 Cach Mang Thang Tam, District 1, Ho Chi Minh City | 85.66 |
| payment-request-01.pdf | full_name | Trống | - | Daniel Moore | 94.92 |
| payment-request-02.jpg | full_name | Trống | - | Ashley Thomas | 95.03 |
| payment-request-03.jpg | full_name | Trống | - | Chloe Anderson | 95.15 |
| transfer-request-01.jpg | start_date | Trống | - | 10/16/2026 | 95.24 |
| transfer-request-02.jpg | start_date | Trống | - | 06/06/2026 | 95.20 |
| transfer-request-03.jpg | start_date | Trống | - | 07/20/2026 | 95.19 |

Năm slot ngày thanh toán: Queries trả phần Text của QUERY_RESULT bị cắt còn "Day N", trong khi raw FORMS có cặp KEY "Salary payment date"/"Rent payment date" nối với VALUE đủ câu "Day N of each month". Slot `sale-contract-01.pdf` / `seller_address`: query địa chỉ người bán nhận hai kết quả, Queries lấy câu trang 2 confidence 94.0 mang địa chỉ giao hàng theo quy tắc confidence cao nhất và chấm Sai, trong khi câu trang 1 confidence 87.0 đúng GT. Raw FORMS có hai cặp `Address:`, ứng với `seller_address` ("389 Cach Mang Thang Tam, District 1, Ho Chi Minh City", pair_confidence 85.66) và `buyer_address` ("144 Phan Xich Long, Thu Duc City, Ho Chi Minh City"); cả hai slot đúng. Sáu slot trống: ba file payment-request và ba file transfer-request là ảnh JPG hoặc PDF 1 trang gọi sync; raw FORMS của các file này có đủ cặp KEY-VALUE cho field đó, ví dụ "Full name:" → "Daniel Moore" và "Start date:" → "10/16/2026". Cả 12 slot đều đúng theo compare mode của field.

## Theo loại tài liệu

| Loại | Số file | Slot | Đúng | Sai | Trống | Đã trả lời | Accuracy | Coverage | Đúng/đã trả lời |
|---|---|---|---|---|---|---|---|---|---|
| lease-agreement | 4 | 55 | 55 | 0 | 0 | 55 | 55/55 (100.0%) | 55/55 (100.0%) | 55/55 (100.0%) |
| employment-contract | 3 | 54 | 54 | 0 | 0 | 54 | 54/54 (100.0%) | 54/54 (100.0%) | 54/54 (100.0%) |
| service-contract | 4 | 44 | 44 | 0 | 0 | 44 | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) |
| sale-contract | 3 | 42 | 42 | 0 | 0 | 42 | 42/42 (100.0%) | 42/42 (100.0%) | 42/42 (100.0%) |
| staff-id-replacement | 4 | 28 | 28 | 0 | 0 | 28 | 28/28 (100.0%) | 28/28 (100.0%) | 28/28 (100.0%) |
| leave-application | 3 | 27 | 27 | 0 | 0 | 27 | 27/27 (100.0%) | 27/27 (100.0%) | 27/27 (100.0%) |
| payment-request | 3 | 24 | 24 | 0 | 0 | 24 | 24/24 (100.0%) | 24/24 (100.0%) | 24/24 (100.0%) |
| transfer-request | 3 | 24 | 24 | 0 | 0 | 24 | 24/24 (100.0%) | 24/24 (100.0%) | 24/24 (100.0%) |
| student-confirmation | 3 | 21 | 21 | 0 | 0 | 21 | 21/21 (100.0%) | 21/21 (100.0%) | 21/21 (100.0%) |
| Tổng | 30 | 319 | 319 | 0 | 0 | 319 | 319/319 (100.0%) | 319/319 (100.0%) | 319/319 (100.0%) |

Năm loại tài liệu Queries có slot sai hoặc trống (lease-agreement, employment-contract, sale-contract, payment-request, transfer-request) đều đạt 100% với FORMS. Bốn loại còn lại Task 2 đã đúng toàn bộ, Task 3 giữ nguyên.

## Theo định dạng

| Định dạng | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| PDF (21 file) | 249 | 249 | 0 | 0 | 249/249 (100.0%) | 249/249 (100.0%) |
| JPG (9 file) | 70 | 70 | 0 | 0 | 70/70 (100.0%) | 70/70 (100.0%) |

Cả 21 PDF và 9 JPG đúng toàn bộ slot. Ở Task 2, toàn bộ 6 slot sai nằm ở PDF và 5 trong 6 slot trống nằm ở JPG.

## Theo trang ground truth

| Trang | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Trang 1 (266 slot) | 266 | 266 | 0 | 0 | 266/266 (100.0%) | 266/266 (100.0%) |
| Trang 2 (53 slot) | 53 | 53 | 0 | 0 | 53/53 (100.0%) | 53/53 (100.0%) |

Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20), sale-contract (12). Năm trong sáu slot Queries sai nằm ở trang 2; FORMS đúng cả 53 slot trang 2. Cột trang ở bảng này là `gt_page` của ground truth: block KEY/VALUE trong response sync không có trường Page, nên cột `page` trong `benchmark/results/forms-slots.csv` bằng 0 cho 168 slot sync.

## Theo đường gọi

| Đường gọi | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Sync, 1 trang (FORMS) | 168 | 168 | 0 | 0 | 168/168 (100.0%) | 168/168 (100.0%) |
| Async, nhiều trang (FORMS) | 151 | 151 | 0 | 0 | 151/151 (100.0%) | 151/151 (100.0%) |
| Không rõ đường gọi (raw không ghi route) | 0 | 0 | 0 | 0 | 0/0 (-) | 0/0 (-) |

Nhóm sync gồm 20 file 1 trang (11 PDF, 9 JPG), 168 slot. Nhóm async gồm 10 PDF nhiều trang (3 employment-contract, 4 lease-agreement, 3 sale-contract), 151 slot. Ở Task 2, 6 slot sai nằm hết ở async và 6 slot trống nằm hết ở sync; FORMS đúng cả hai nhóm.

Backend hiện định tuyến mọi PDF sang async (`MODE_BY_TYPE`, `src/backend/handler.py:38`), còn benchmark chia theo số trang và gọi sync cho PDF 1 trang. Dòng "Sync, 1 trang (FORMS)" là số liệu của benchmark; ứng dụng đi async với mọi PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai. FORMS không gửi `QueriesConfig`; sync gửi `FeatureTypes = ["FORMS"]`, async cũng vậy.

## Theo field

50 field xuất hiện trong 319 slot và cả 50 field đúng 100% slot. Những field nhiều slot nhất: `address` 24, `full_name` 23, `tax_id` 21, `authorized_representative` 21, `company_name` 17, `date_of_birth` 16, `id_number` 14. Bảng đủ 50 field ở `benchmark/results/forms-summary.md`. Năm field Queries có slot sai hoặc trống (`address`, `full_name`, `rent_payment_date`, `salary_payment_date`, `start_date`) đều đạt 100% với FORMS.

## Cặp ghép theo thứ tự

Tổng 319 cặp ghép với slot: 319 cặp khớp chính xác (pair_source = exact), 0 cặp ghép theo thứ tự (pair_source = order). Trong 30 file có 31 nhóm (file, field) có nhiều hơn một slot, tổng 62 slot, 10 file; các cặp trong nhóm đều khớp exact theo giá trị ground truth nên không cần ghép theo thứ tự. Ví dụ `service-contract-02.pdf` / `company_name` có hai slot cùng giá trị "DONG DUONG LOGISTICS JOINT STOCK COMPANY", hai cặp đều exact với pair_confidence 94.94 và 95.10. Mục 7.3 yêu cầu rà tay mọi cặp pair_source = order; không có cặp nào thuộc diện này. File ghép đầy đủ ở `benchmark/forms-pairs.csv`.

## Kiểm tra 5 cặp đầu mỗi file

Kiểm 150 cặp đầu (tối đa 5 cặp mỗi file, theo thứ tự đọc) với nhãn trong `forms-key-map.csv`: 134 cặp khớp, 16 cặp lệch ở 14 file.

| Key raw | Số cặp lệch | File |
|---|---|---|
| To: | 10 | leave-application-01.jpg, -02.pdf, -03.pdf; staff-id-replacement-01.jpg, -02.pdf, -03.jpg, -04.pdf; transfer-request-01.jpg, -02.jpg, -03.jpg |
| SERVICE AGREEMENT NO. | 4 | service-agreement-01.pdf, service-contract-01.pdf, -02.pdf, -03.pdf |
| This agreement is made on | 2 | service-contract-01.pdf, service-contract-03.pdf |

Cả 16 cặp lệch là key thật nằm ngoài 50 nhãn của `forms-key-map.csv`, không có nhãn nào trong bảng trùng với chúng; text ghép theo CHILD đúng thứ tự và các cặp này cũng xuất hiện lại trong `unmapped_keys`. Theo mục 7.1, lần chấm đầu `python -X utf8 benchmark/score.py --feature forms` dừng với exit code 2 và chỉ ghi `benchmark/results/forms-first5-check.csv`. Sau khi đối chiếu 16 cặp, lần chấm thứ hai chạy với `--ack-first5-warnings` để exit 0; 16 cặp lệch được giữ trong mục `parse_warnings` của `forms-summary.md`. `forms-key-map.csv` giữ nguyên 50 nhãn, không thêm key sau khi thấy raw. Bảng đầy đủ 150 dòng ở `benchmark/results/forms-first5-check.csv`.

## unmapped_keys

Có 120 cặp KEY-VALUE không vào accuracy/coverage. Trong đó 118 cặp lý do `key_not_in_map`, thuộc 31 key chuẩn hoá khác nhau; 2 cặp lý do `field_not_in_doc_type`. 58 cặp có value rỗng. Cộng với 319 cặp khớp slot, 319 + 120 = 439 cặp, đúng bằng số cặp KEY-VALUE trong 30 raw.

| Nhóm key | Số cặp | Value rỗng | Ví dụ |
|---|---|---|---|
| Chữ ký (`(Sign and print full name)` và biến thể có tiền tố) | 34 | 31 | "EMPLOYEE (Sign and print full name)", "LESSEE (Sign and print full name)", "(Sign and print full name)" |
| Tiêu đề `ARTICLE ...` | 21 | 0 | "ARTICLE 1. GOODS", "ARTICLE 3. EMPLOYEE OBLIGATIONS" |
| `To:` | 10 | 0 | value "Human Resources Department" (4), "Board of Directors and Human Resources Department" (3), "Board of Directors" (3) |
| `REASON` (field_not_in_doc_type) | 2 | 0 | transfer-request-01.jpg và transfer-request-02.jpg |
| Key khác | 53 | 27 | "Applicant", "Requester", "Chief Accountant", "LESSOR", "LESSEE", "SELLER", "BUYER", "SERVICE AGREEMENT NO.", "reason for application", "attached documents", "representative of party b" |

Hai cặp `field_not_in_doc_type` là `REASON` ở `transfer-request-01.jpg` (key_confidence 64.53) và `transfer-request-02.jpg` (59.02): key map tới field `reason`, nhưng `reason` không thuộc danh sách field của loại transfer-request, nên cặp không được tính đúng và không tính sai. Nhóm key khác gồm các nhãn in trên mẫu nhưng không có trong manifest và GT, ví dụ "Applicant", "Requester", "Chief Accountant", "SERVICE AGREEMENT NO.", "reason for application", "attached documents", "confirmation", cùng vài key không giống nhãn như "of the" (3 cặp) và câu "The lessor agrees to let the lessee use" (2 biến thể, 2 cặp).

Số cặp unmapped theo loại tài liệu:

| Loại | Số cặp unmapped |
|---|---|
| service-contract | 30 |
| lease-agreement | 22 |
| staff-id-replacement | 16 |
| sale-contract | 13 |
| transfer-request | 11 |
| employment-contract | 8 |
| payment-request | 8 |
| leave-application | 6 |
| student-confirmation | 6 |

Cả 30 file đều có ít nhất một cặp unmapped. Bảng đầy đủ ở `benchmark/results/forms-unmapped-keys.csv`; không key nào trong nhóm này được tính vào đúng, sai hay trống.

## extra_pairs và lỗi cấu trúc KEY-VALUE

Không có extra_pairs. Không có KEY nào thiếu VALUE và không có VALUE nào thiếu KEY; hai bảng `benchmark/results/forms-extra-pairs.csv` và `benchmark/results/forms-structural-errors.csv` chỉ có dòng tiêu đề.

## Slot không chấm được (excluded)

| File | Loại | Alias | Lần xuất hiện | Field | Ghi chú |
|---|---|---|---|---|---|
| lease-agreement-01.pdf | lease-agreement | lessee_address | 2 | address | GT chỉ có một dòng address (lessor); mẫu không có dòng địa chỉ lessee nên không có đáp án chuẩn cho lessee_address |

Raw FORMS của `lease-agreement-01.pdf` chỉ có một cặp address ("Address:" → "220 Cach Mang Thang Tam Street, District 10, Ho Chi Minh City") ứng với slot lần 1. Bảng excluded ở `benchmark/results/forms-excluded.csv`.

## Confidence

Phạm vi là 319 slot scorable đã trả lời (nhãn Đúng hoặc Sai) và có confidence khác null; slot Trống không vào mẫu số. FORMS dùng pair_confidence = min(key_confidence, value_confidence) theo mục 7.5; Queries dùng Confidence của QUERY_RESULT.

| Chỉ số | Công thức | Queries | FORMS |
|---|---|---|---|
| n (slot có confidence) | Số slot Đúng hoặc Sai có confidence khác null | 313 | 319 |
| Slot đã trả lời nhưng thiếu confidence | Số slot Đúng hoặc Sai có confidence null | 0 | 0 |
| Mean confidence nhóm Đúng | Tổng confidence các câu Đúng / số câu Đúng đã trả lời | 96.64 (n = 307) | 94.81 (n = 319) |
| Median confidence nhóm Đúng | Trung vị confidence các câu Đúng | 99.00 (n = 307) | 95.05 (n = 319) |
| Mean confidence nhóm Sai | Tổng confidence các câu Sai / số câu Sai đã trả lời | 67.33 (n = 6) | - (n = 0) |
| Median confidence nhóm Sai | Trung vị confidence các câu Sai | 61.00 (n = 6) | - (n = 0) |
| false_high_rate (Sai có confidence ≥ 80 / tổng Sai đã trả lời) | Số câu Sai có confidence ≥ 80 / tổng số câu Sai đã trả lời | 1/6 (16.7%) | 0/0 (-) |
| missed_low_rate (Đúng có confidence < 80 / tổng Đúng đã trả lời) | Số câu Đúng có confidence < 80 / tổng số câu Đúng đã trả lời | 8/307 (2.6%) | 0/319 (0.0%) |
| Mean confidence mọi slot đã trả lời | Tổng confidence mọi slot đã trả lời / n | 96.08 (n = 313) | 94.81 (n = 319) |
| Median confidence mọi slot đã trả lời | Trung vị confidence mọi slot đã trả lời | 99.00 (n = 313) | 95.05 (n = 319) |
| Min confidence | Giá trị nhỏ nhất trong mọi slot đã trả lời | 51.00 | 80.00 |
| Max confidence | Giá trị lớn nhất trong mọi slot đã trả lời | 100.00 | 95.67 |

Ngưỡng 80 lấy từ `LOW_CONFIDENCE_THRESHOLD` (`src/backend/handler.py:30`) và `docs/architecture/api-contract.md:224`. Nhóm rỗng ghi "-", không ghi 0.

Không slot FORMS nào rơi dưới ngưỡng 80; hai slot đúng bằng 80.00. Nếu lọc bỏ slot dưới 80 thì 319 slot FORMS còn nguyên, khác với Queries mất 13 slot (8 đúng, 5 sai). Hai slot thấp nhất là `employment-contract-02.pdf` / `address` và `sale-contract-03.pdf` / `address`, cùng 80.00. Năm slot thấp kế tiếp: `employment-contract-03.pdf` / `address` 84.51, `sale-contract-01.pdf` / `address` 85.66, `leave-application-01.jpg` / `reason` 89.97, `employment-contract-01.pdf` / `address` 91.18, `leave-application-02.pdf` / `reason` 92.78. Bốn slot thấp nhất đều thuộc field `address`; slot thấp nhất ngoài `address` là `leave-application-01.jpg` / `reason` 89.97. Trên mẫu này, ngưỡng 80 không kích hoạt cảnh báo cho slot FORMS nào, nên bộ số liệu chưa cho biết ngưỡng có phân biệt được câu sai của FORMS hay không; muốn trả lời cần mẫu có câu FORMS sai.

Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế.

### Kiểm tra schema confidence FORMS (mục 7.5)

KEY_VALUE_SET: 439 block KEY, 439 block VALUE trong 30 file raw. WORD con của KEY/VALUE: 2735 block, trong đó 2735 block có Confidence. schema_ok: có, ở cả 90 dòng (30 file × 3 nhóm).

| Nhóm block | Số block | Confidence hợp lệ (0-100) | Thiếu Confidence | Không phải số | Ngoài 0-100 | Min | Max |
|---|---|---|---|---|---|---|---|
| KEY | 439 | 439 | 0 | 0 | 0 | 34.67 | 99.56 |
| VALUE | 439 | 439 | 0 | 0 | 0 | 34.67 | 99.56 |
| WORD con của KEY/VALUE | 2735 | 2735 | 0 | 0 | 0 | 50.04 | 100.00 |

Cả KEY và VALUE đều có Confidence là số trong 0-100: key_confidence lấy Confidence của block KEY, value_confidence lấy của block VALUE, pair_confidence = min(key_confidence, value_confidence). Trong 439 cặp, key_confidence bằng value_confidence ở cả 439 cặp. Ba cột có trong `benchmark/results/forms-slots.csv`; `key_confidence` và `value_confidence` có trong `benchmark/forms-pairs.csv`. Bảng theo từng file ở `benchmark/results/forms-confidence-schema.csv`; `benchmark/results/forms-confidence-evidence.csv` mới có dòng tiêu đề vì không có slot thiếu hoặc lỗi confidence để ghi bằng chứng. Word có hay không có Confidence không ảnh hưởng bước này.

## Latency

| Feature | Kịch bản | n | Mean (s) | Median (s) | Min (s) | Max (s) | File có số đo | Thời điểm đo (UTC) | Region |
|---|---|---|---|---|---|---|---|---|---|
| QUERIES | Sync, 1 trang (Queries) | 20 | 2.69 | 2.59 | 1.95 | 3.92 | 20/20 | 2026-12-30T11:58:04.765Z .. 2026-12-30T11:59:38.235Z | us-east-1 |
| QUERIES | Async, nhiều trang (Queries) | 10 | 7.97 | 5.57 | 4.84 | 22.31 | 10/10 | 2026-12-30T11:56:45.006Z .. 2026-12-30T11:58:43.337Z | us-east-1 |
| FORMS | Sync, 1 trang (FORMS) | 20 | 2.77 | 2.86 | 2.05 | 3.68 | 20/20 | 2026-12-31T07:07:30.752Z .. 2026-12-31T07:09:06.897Z | us-east-1 |
| FORMS | Async, nhiều trang (FORMS) | 10 | 5.81 | 5.46 | 4.62 | 8.86 | 10/10 | 2026-12-31T07:06:35.631Z .. 2026-12-31T07:08:12.678Z | us-east-1 |

Thời gian đo bằng `time.perf_counter()` chỉ quanh lời gọi API. Sync tính từ trước AnalyzeDocument tới khi nhận đủ response với `FeatureTypes = ["FORMS"]`, không gửi `QueriesConfig`. Async tính từ trước StartDocumentAnalysis tới khi job SUCCEEDED và lấy đủ mọi trang NextToken của GetDocumentAnalysis. Lần GetDocumentAnalysis đầu gọi ngay, các lần sau cách nhau cố định 1 giây, nên số async có độ phân giải 1 giây. Mỗi file gọi đúng một lần, không retry; file lỗi đếm riêng và không vào bảng này (lượt đo không có file lỗi). Probe không tính.

Hai feature đo ở hai ngày: Queries ngày 30/12/2026, FORMS ngày 31/12/2026, cùng 30 file, cùng máy, cùng region us-east-1. Đây không phải thí nghiệm đối chứng xen kẽ; khi so sánh trực tiếp phải đọc kèm hai mốc thời gian trong bảng.

Tổng thời gian sync của 20 file là 55.50 s. Tổng thời gian async của 10 file là 58.11 s. Cả 30 file cộng lại 113.61 s qua 70 lần gọi API. Theo timestamp trong `forms-timing.csv`, khoảng async (07:06:35.631Z đến 07:08:12.678Z) và khoảng sync (07:07:30.752Z đến 07:09:06.897Z) chồng nhau 41.93 s; thời gian treo từ file đầu tới file cuối là 2 phút 31 giây.

Async dùng 50 lần gọi: 10 lần StartDocumentAnalysis và 40 lần GetDocumentAnalysis. Trong 58.11 s của async, 23.01 s là thời gian gọi GetDocumentAnalysis, 30.00 s là 30 lần chờ 1 giây giữa các lần poll, còn 5.10 s cho 10 lần StartDocumentAnalysis và phần còn lại. Chờ poll chiếm 30.00/58.11 (51.6%) thời gian async. Không file async nào cần trang NextToken thứ hai (`next_token_pages` bằng 0 ở cả 10 file). Với Queries, async là 79.66 s, 66 lần gọi (10 Start, 56 Get), 46.0 s chờ poll (57.7%), 28.48 s gọi Get. FORMS async ngắn hơn 21.55 s chủ yếu vì ít lần poll hơn: 40 lần Get so với 56 lần Get.

Sync chia theo định dạng:

| Nhóm | n | Mean (s) | Min (s) | Max (s) |
|---|---|---|---|---|
| PDF, 1 trang | 11 | 3.09 | 2.63 | 3.68 |
| JPG, 1 trang | 9 | 2.40 | 2.05 | 3.05 |

Sync PDF chậm hơn sync JPG trung bình 0.69 s (3.09 so với 2.40). Ở Queries mức chênh này là 1.00 s (3.14 so với 2.14); khác định dạng vẫn đi cùng hướng ở cả hai feature.

Async chia theo loại tài liệu:

| Loại | n | Mean (s) | Median (s) |
|---|---|---|---|
| employment-contract | 3 | 6.83 | 6.17 |
| lease-agreement | 4 | 5.49 | 5.55 |
| sale-contract | 3 | 5.23 | 5.36 |

Ba file employment-contract mất 5.44 s, 6.17 s và 8.86 s; file chậm nhất là `employment-contract-01.pdf` với 6 lần poll và 2.55 s trong các lần gọi Get. Chín file async còn lại nằm trong khoảng 4.62 đến 6.23 s. Queries async ở employment-contract có mean 13.18 s và `employment-contract-01.pdf` mất 22.31 s.

So sánh từng file giữa hai feature (cùng timestamp đã ghi ở trên, không cùng ngày):

| Nhóm | FORMS nhanh hơn | FORMS chậm hơn | Ghi chú |
|---|---|---|---|
| Sync, 1 trang (20 file) | 7 file | 13 file | Tỉ lệ FORMS/Queries từ 0.75 (`student-confirmation-01.pdf` 3.48 s → 2.63 s) đến 1.44 (`payment-request-02.jpg` 2.13 s → 3.05 s) |
| Async, nhiều trang (10 file) | 7 file | 3 file | Chậm hơn ở `lease-agreement-01.pdf` (5.32 → 6.23 s), `sale-contract-01.pdf` (4.87 → 5.36 s), `sale-contract-03.pdf` (4.84 → 5.43 s); giảm nhiều nhất ở `employment-contract-01.pdf` (22.31 → 8.86 s) |

Tổng 30 file: Queries 133.43 s (sync 53.77 + async 79.66), FORMS 113.61 s (sync 55.50 + async 58.11). Chênh lệch tổng nằm ở async (FORMS nhanh hơn 21.55 s); sync FORMS chậm hơn Queries 1.73 s tổng và có 13 file chậm hơn. Cỡ mẫu 20 và 10 file, hai ngày đo khác nhau; các tỉ lệ trên chỉ mô tả lượt đo này.

### Chi tiết async FORMS

| File | Số lần poll | Thời gian poll (s) | Trang NextToken | Số lời gọi API | Latency (s) | JobStatus |
|---|---|---|---|---|---|---|
| employment-contract-01.pdf | 6 | 2.55 | 0 | 7 | 8.86 | SUCCEEDED |
| employment-contract-02.pdf | 4 | 2.77 | 0 | 5 | 6.17 | SUCCEEDED |
| employment-contract-03.pdf | 4 | 2.01 | 0 | 5 | 5.44 | SUCCEEDED |
| lease-agreement-01.pdf | 4 | 2.84 | 0 | 5 | 6.23 | SUCCEEDED |
| lease-agreement-02.pdf | 4 | 2.04 | 0 | 5 | 5.48 | SUCCEEDED |
| lease-agreement-03.pdf | 3 | 2.22 | 0 | 4 | 4.62 | SUCCEEDED |
| lease-agreement-04.pdf | 4 | 2.19 | 0 | 5 | 5.62 | SUCCEEDED |
| sale-contract-01.pdf | 4 | 1.89 | 0 | 5 | 5.36 | SUCCEEDED |
| sale-contract-02.pdf | 3 | 2.48 | 0 | 4 | 4.89 | SUCCEEDED |
| sale-contract-03.pdf | 4 | 2.01 | 0 | 5 | 5.43 | SUCCEEDED |

JobId của từng file nằm trong mục async của `benchmark/results/forms-summary.md` và cột `job_id` của `forms-timing.csv`.

## Số lần gọi Textract

Lượt FORMS: 70 lần gọi (20 AnalyzeDocument sync, 10 StartDocumentAnalysis, 40 GetDocumentAnalysis). Không gặp ThrottlingException hay HTTP 429. Cộng với các lượt đã ghi ở Task 2 (benchmark Queries 86, tải thử 5, kịch bản lỗi 16), tuần 4 có 177 lần gọi được ghi lại. Kịch bản lỗi và tải thử thuộc Task 2, không lặp lại cho FORMS.

## Giới hạn

30 mẫu tổng hợp tiếng Anh, 9 loại tài liệu, mỗi loại 3 đến 4 file. Một region, một tài khoản, một khoảng thời gian đo mỗi feature. Đo qua SDK gọi trực tiếp Textract, không có độ trễ của API Gateway và Lambda. Latency phụ thuộc mạng phía client. Async poll cố định 1 giây nên số async có sai số tới 1 giây. PDF 1 trang gọi sync khác định tuyến backend (mọi PDF sang async). FORMS chỉ trả các cặp KEY-VALUE mà Textract nhận ra; key ngoài `forms-key-map.csv` không được tính và không gán theo tên gần giống, nên 120 cặp unmapped và 16 cặp lệch ở kiểm tra 5 cặp đầu là giới hạn của bảng nhãn chứ không ảnh hưởng accuracy. Confidence FORMS là pair_confidence = min(key_confidence, value_confidence), không phải xác suất đúng; không slot nào dưới ngưỡng 80 nên lượt đo chưa kiểm được ngưỡng cảnh báo cho FORMS. Hai feature đo ở hai ngày khác nhau. Kịch bản lỗi, tải thử và quy tắc chọn khi một query có nhiều kết quả thuộc Task 2; FORMS không có tình huống nhiều kết quả tương đương. Ground truth đối chiếu tự động một phần và rà bằng mắt. n = 30, kết quả mô tả, không kiểm định giả thuyết và không ngoại suy.

## Chạy lại

Chạy tuần tự trên máy có credentials còn hạn:

```
python -X utf8 benchmark/run_forms.py --region us-east-1
python -X utf8 benchmark/score.py --feature forms
python -X utf8 benchmark/score.py --feature forms --ack-first5-warnings
python -X utf8 -m pytest -q benchmark/test_forms.py benchmark/test_score.py benchmark/test_plan.py
```

`run_forms.py --dry-run` in danh sách 30 file và số slot, không gọi API. `run_forms.py` chỉ chạy file chưa có trong `forms-timing.csv`; lượt đo này chạy một lần cho đủ 30 file. `score.py --feature forms` đọc raw local, không gọi Textract. Lần chấm đầu không có `--ack-first5-warnings` sẽ dừng exit 2 nếu có cặp trong 5 cặp đầu lệch `forms-key-map.csv` (mục 7.1); thêm cờ đó thì scorer ghi tiếp và để 16 cặp lệch ở `parse_warnings`.

## Sai sót trong lượt đo

- Trước khi chạy, credentials Learner Lab hết hạn nên STS trả `ExpiredToken` rồi `InvalidClientTokenId`; trong lúc đó không gọi Textract lần nào. Sau khi file `~/.aws/credentials` được cập nhật đủ `aws_session_token`, STS xác nhận đúng tài khoản 382009256711 và lượt đo chạy bình thường.
- Lần chấm đầu `python -X utf8 benchmark/score.py --feature forms` dừng exit 2 theo mục 7.1: 16/150 cặp đầu lệch `forms-key-map.csv`, lúc đó chỉ có `forms-first5-check.csv` được ghi. Đối chiếu thấy 16 cặp là key thật ngoài 50 nhãn (mục Kiểm tra 5 cặp đầu), sau đó chạy lại với `--ack-first5-warnings`; 16 cặp lệch nằm trong `parse_warnings`.
- Block KEY/VALUE của sync không có trường Page, nên cột `page` trong `benchmark/results/forms-slots.csv` bằng 0 cho 168 slot sync. Bảng theo trang dùng `gt_page`; các phân tích trang trong bài cũng dựa trên trang của ground truth.
- `benchmark/results/forms-confidence-evidence.csv` chỉ có dòng tiêu đề vì không slot nào thiếu confidence hay có confidence ngoài 0-100.

## Bằng chứng

- `benchmark/results/forms-summary.md`: bảng tổng hợp do scorer sinh, gồm bảng so sánh Queries/FORMS.
- `benchmark/results/forms-slots.csv`: 319 slot kèm nhãn, key/value confidence, pair_confidence, trang, latency.
- `benchmark/forms-pairs.csv`: 319 cặp KEY-VALUE ghép slot, 319 cặp pair_source = exact.
- `benchmark/results/forms-unmapped-keys.csv`: 120 cặp unmapped.
- `benchmark/results/forms-excluded.csv`: 1 slot excluded.
- `benchmark/results/forms-first5-check.csv`: 150 cặp đầu, 16 cặp lệch.
- `benchmark/results/forms-confidence-schema.csv`: 90 dòng (30 file × 3 nhóm block), schema_ok ở cả 90 dòng.
- `benchmark/results/forms-extra-pairs.csv`, `benchmark/results/forms-structural-errors.csv`, `benchmark/results/forms-confidence-evidence.csv`: chỉ có dòng tiêu đề.
- `benchmark/results/forms-timing.csv`: 30 dòng thời gian, số lần gọi, số lần poll, NextToken.
- `evidence/w4/sv1/raw/forms/`: raw 30 file (2,834,446 byte).
- `s3://idp-docs-382009256711/benchmark/raw/forms/` và `s3://idp-docs-382009256711/benchmark/inputs/forms/`: bản trên S3, mỗi prefix 30 object.
