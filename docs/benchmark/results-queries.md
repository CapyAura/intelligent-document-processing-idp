# Kết quả đo Textract Queries tuần 4 (Task 2)

320 slot cấu hình, 1 excluded, 319 chấm được

Phép đo chạy ngày 30/12/2026, region us-east-1, tài khoản 382009256711, gọi thẳng SDK AnalyzeDocument và StartDocumentAnalysis bằng LabRole, không qua API Gateway hay Lambda. 30 file mẫu trong `samples/` nằm ở `s3://idp-docs-382009256711/benchmark/inputs/queries/` (30 object). Raw của 30 file nằm ở `evidence/w4/sv1/raw/queries/` (khoảng 2.5 MB) và `s3://idp-docs-382009256711/benchmark/raw/queries/` (30 object, 2,523,004 byte). Số trong bài khớp với `benchmark/results/queries-summary.md`, chấm lại từ raw lúc 2026-12-30T12:08:11.120Z.

## Metric và công thức

Mẫu số là 319 slot chấm được, lấy từ `benchmark/gt-aligned.csv`. Mỗi slot là một cặp (file, alias) trong ground truth.

- Accuracy = đúng / 319
- Coverage = đã trả lời / 319, với đã trả lời = đúng + sai
- Đúng/đã trả lời = đúng / (đúng + sai); nhóm trả lời 0 slot ghi "-"
- Trống là slot không có đáp án: null, chuỗi rỗng, chỉ khoảng trắng, hoặc không có kết quả. Không có điểm một phần.

Chuẩn hoá NFKC, trim, gộp khoảng trắng. Khi so khớp, 166 slot (25 field) dùng casefold và 153 slot (25 field) dùng exact_case. Slot `lease-agreement-01.pdf` / `lessee_address` (lần 2) là excluded: GT chỉ có một dòng address của lessor và mẫu không có dòng địa chỉ lessee, nên slot này không nằm trong correct, wrong, blank hay 319. Phần trăm ghi 1 chữ số thập phân và luôn kèm tử/mẫu.

## Tổng quan

Accuracy 307/319 (96.2%). Coverage 313/319 (98.1%). Đúng trên đã trả lời 307/313 (98.1%). Phân loại: Đúng 307, Sai 6, Trống 6. Cả 30 file chạy xong, không file nào lỗi, không retry.

| Feature | Trạng thái | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|---|
| QUERIES | đã đo | 319 | 307 | 6 | 6 | 307/319 (96.2%) | 313/319 (98.1%) |
| FORMS | chưa đo (Task 3) | - | - | - | - | - | - |

FORMS chưa có số nên chưa so sánh được với QUERIES. Bảng so sánh hai feature điền ở Task 3, không đoán số.

## Theo loại tài liệu

| Loại | Số file | Slot | Đúng | Sai | Trống | Đã trả lời | Accuracy | Coverage | Đúng/đã trả lời |
|---|---|---|---|---|---|---|---|---|---|
| lease-agreement | 4 | 55 | 53 | 2 | 0 | 55 | 53/55 (96.4%) | 55/55 (100.0%) | 53/55 (96.4%) |
| employment-contract | 3 | 54 | 51 | 3 | 0 | 54 | 51/54 (94.4%) | 54/54 (100.0%) | 51/54 (94.4%) |
| service-contract | 4 | 44 | 44 | 0 | 0 | 44 | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) |
| sale-contract | 3 | 42 | 41 | 1 | 0 | 42 | 41/42 (97.6%) | 42/42 (100.0%) | 41/42 (97.6%) |
| staff-id-replacement | 4 | 28 | 28 | 0 | 0 | 28 | 28/28 (100.0%) | 28/28 (100.0%) | 28/28 (100.0%) |
| leave-application | 3 | 27 | 27 | 0 | 0 | 27 | 27/27 (100.0%) | 27/27 (100.0%) | 27/27 (100.0%) |
| payment-request | 3 | 24 | 21 | 0 | 3 | 21 | 21/24 (87.5%) | 21/24 (87.5%) | 21/21 (100.0%) |
| transfer-request | 3 | 24 | 21 | 0 | 3 | 21 | 21/24 (87.5%) | 21/24 (87.5%) | 21/21 (100.0%) |
| student-confirmation | 3 | 21 | 21 | 0 | 0 | 21 | 21/21 (100.0%) | 21/21 (100.0%) | 21/21 (100.0%) |
| Tổng | 30 | 319 | 307 | 6 | 6 | 313 | 307/319 (96.2%) | 313/319 (98.1%) | 307/313 (98.1%) |

Payment-request và transfer-request mất coverage ở đúng một field mỗi loại, cả 3 file của loại đều trống. Bốn loại service-contract, staff-id-replacement, leave-application, student-confirmation đúng toàn bộ slot. Ba loại còn lại có slot sai, không có slot trống.

## Theo định dạng

| Định dạng | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| PDF (21 file) | 249 | 242 | 6 | 1 | 242/249 (97.2%) | 248/249 (99.6%) |
| JPG (9 file) | 70 | 65 | 0 | 5 | 65/70 (92.9%) | 65/70 (92.9%) |

Cả 6 slot sai đều ở PDF. Trong 6 slot trống, 1 ở PDF (payment-request-01.pdf) và 5 ở JPG.

## Theo trang ground truth

| Trang | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Trang 1 (266 slot) | 266 | 259 | 1 | 6 | 259/266 (97.4%) | 260/266 (97.7%) |
| Trang 2 (53 slot) | 53 | 48 | 5 | 0 | 48/53 (90.6%) | 53/53 (100.0%) |

Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20), sale-contract (12). Năm slot sai trang 2 là nhóm câu trả lời "Day N" phân tích bên dưới; slot sai trang 1 là `sale-contract-01.pdf` / `seller_address`. Cả 6 slot trống đều thuộc trang 1. Cột trang ở đây là trang của dòng ground truth.

## Theo đường gọi

| Kịch bản | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Sync, 1 trang (Queries) | 168 | 162 | 0 | 6 | 162/168 (96.4%) | 162/168 (96.4%) |
| Async, nhiều trang (Queries) | 151 | 145 | 6 | 0 | 145/151 (96.0%) | 151/151 (100.0%) |

6 slot sai nằm hết ở async, 6 slot trống nằm hết ở sync. Nhóm sync gồm 20 file 1 trang, 7 đến 11 query mỗi file. Nhóm async gồm 10 PDF nhiều trang (3 employment-contract, 4 lease-agreement, 3 sale-contract), 14 đến 18 query mỗi file.

Backend hiện định tuyến mọi PDF sang async (`MODE_BY_TYPE`, `src/backend/handler.py:38`), còn benchmark chia theo số trang và gọi sync cho PDF 1 trang. Dòng "Sync, 1 trang (Queries)" ghi số liệu của benchmark; ứng dụng đi async với mọi PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai. Một khác biệt nữa ở async: benchmark gửi kèm `Pages: ["*"]` cho mỗi query theo mục 6.2 của protocol, còn `_queries_for` (`src/backend/handler.py:174`) chỉ gửi Text và Alias. Raw tuần 2 gọi async thiếu `Pages` chỉ có kết quả ở trang 1 (18 QUERY và 13 QUERY_RESULT trên `employment-contract-01.pdf`), đây là lý do protocol thêm `Pages: ["*"]` cho PDF nhiều trang.

## Theo field

50 field xuất hiện trong 319 slot; 45 field đúng 100% slot. Năm field dưới 100%:

| Field | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| address | 24 | 23 | 1 | 0 | 23/24 (95.8%) | 24/24 (100.0%) |
| full_name | 23 | 20 | 0 | 3 | 20/23 (87.0%) | 20/23 (87.0%) |
| rent_payment_date | 4 | 2 | 2 | 0 | 2/4 (50.0%) | 4/4 (100.0%) |
| salary_payment_date | 3 | 0 | 3 | 0 | 0/3 (0.0%) | 3/3 (100.0%) |
| start_date | 10 | 7 | 0 | 3 | 7/10 (70.0%) | 7/10 (70.0%) |

Bảng đủ 50 field ở `benchmark/results/queries-summary.md`. Field `address` có 1 slot sai do `seller_address` của `sale-contract-01.pdf`; các slot `address` khác đều đúng. Field `full_name` mất 3 slot trống ở payment-request, `start_date` mất 3 slot trống ở transfer-request.

## Confidence

Phạm vi là 313 slot đã trả lời; cả 313 slot đều có confidence khác null (0 slot thiếu). Slot Trống không có confidence và không nằm trong bảng này.

| Chỉ số | Giá trị |
|---|---|
| n (slot có confidence) | 313 |
| Mean confidence nhóm Đúng | 96.64 (n = 307) |
| Median confidence nhóm Đúng | 99.00 (n = 307) |
| Mean confidence nhóm Sai | 67.33 (n = 6) |
| Median confidence nhóm Sai | 61.00 (n = 6) |
| false_high_rate (Sai có confidence ≥ 80 / tổng Sai) | 1/6 (16.7%) |
| missed_low_rate (Đúng có confidence < 80 / tổng Đúng) | 8/307 (2.6%) |
| Mean confidence mọi slot đã trả lời | 96.08 (n = 313) |
| Median confidence mọi slot đã trả lời | 99.00 (n = 313) |
| Min / Max | 51.00 / 100.00 |

Ngưỡng 80 lấy từ `LOW_CONFIDENCE_THRESHOLD` (`src/backend/handler.py:30`) và `docs/architecture/api-contract.md:224`.

Có 13 slot đã trả lời rơi dưới ngưỡng 80: 8 slot đúng và 5 slot sai. Nếu chỉ tính các slot có confidence từ 80 trở lên thì còn 300 slot, trong đó 299 đúng và 1 sai, tức 299/300 (99.7%) đúng trên đã trả lời và coverage 300/319 (94.0%). Slot sai duy nhất vẫn đạt ngưỡng là `sale-contract-01.pdf` / `seller_address` với confidence 94.0. Năm slot sai còn lại đều dưới 80: 62.0, 60.0, 60.0, 74.0, 54.0. Tám slot đúng bị bỏ nếu lọc theo ngưỡng: `lease-agreement-02.pdf` và `lease-agreement-03.pdf` / `rent_payment_date` (53.0 và 51.0), ba slot `number_of_leave_days` (73.0, 72.0, 73.0), `service-agreement-01.pdf` / `party_a_address` (73.0) và `payment_date` (66.0), `service-contract-03.pdf` / `party_a_address` (79.0).

Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế.

Confidence của FORMS chưa đo, Task 3 mới có.

## Latency

| Feature | Kịch bản | n | Mean (s) | Median (s) | Min (s) | Max (s) | File có số đo | Thời điểm đo (UTC) | Region |
|---|---|---|---|---|---|---|---|---|---|
| QUERIES | Sync, 1 trang | 20 | 2.69 | 2.59 | 1.95 | 3.92 | 20/20 | 11:58:04.765Z .. 11:59:38.235Z ngày 2026-12-30 | us-east-1 |
| QUERIES | Async, nhiều trang | 10 | 7.97 | 5.57 | 4.84 | 22.31 | 10/10 | 11:56:45.006Z .. 11:58:43.337Z ngày 2026-12-30 | us-east-1 |
| FORMS | Sync | - | - | - | - | - | - | - | - |
| FORMS | Async | - | - | - | - | - | - | - | - |

Thời gian đo bằng `time.perf_counter()` chỉ quanh lời gọi API. Sync tính từ trước AnalyzeDocument tới khi nhận đủ response. Async tính từ trước StartDocumentAnalysis tới khi job SUCCEEDED và lấy đủ mọi trang NextToken. Lần GetDocumentAnalysis đầu gọi ngay, các lần sau cách nhau cố định 1 giây, nên số async có độ phân giải 1 giây. Mỗi file gọi đúng một lần, không retry; file lỗi đếm riêng và không vào bảng này (lượt đo không có file lỗi). Probe không tính.

Tổng thời gian sync của 20 file là 53.77 s. Tổng thời gian async của 10 file là 79.66 s. Cả 30 file cộng lại 133.43 s qua 86 lần gọi API. Theo timestamp trong `queries-timing.csv`, khoảng async (11:56:45.006Z đến 11:58:43.337Z) và khoảng sync (11:58:04.765Z đến 11:59:38.235Z) chồng nhau 38.57 s.

Async dùng 66 lần gọi: 10 lần StartDocumentAnalysis và 56 lần GetDocumentAnalysis. Trong 79.66 s của async, 28.48 s là thời gian gọi GetDocumentAnalysis, 46.0 s là 46 lần chờ 1 giây giữa các lần poll, còn 5.19 s cho 10 lần StartDocumentAnalysis và phần còn lại. Chờ poll chiếm 46.0/79.66 (57.7%) thời gian async. Không file async nào cần trang NextToken thứ hai (`next_token_pages` bằng 0 ở cả 10 file).

Sync chia theo định dạng và số query:

| Nhóm | n | Mean (s) | Min (s) | Max (s) |
|---|---|---|---|---|
| PDF, 1 trang | 11 | 3.14 | 2.58 | 3.92 |
| JPG, 1 trang | 9 | 2.14 | 1.95 | 2.29 |
| 7 query | 7 | 2.61 | 2.08 | 3.48 |
| 8 query | 6 | 2.19 | 1.95 | 2.75 |
| 9 query | 3 | 2.58 | 2.26 | 2.89 |
| 11 query | 4 | 3.65 | 3.30 | 3.92 |

Nhóm 11 query gồm toàn bộ 4 file service-contract, cả 4 đều là PDF 1 trang, nên số query đi cùng định dạng và loại tài liệu, không tách được tác động riêng của số query từ dữ liệu này. Sync PDF chậm hơn sync JPG trung bình 1.00 s (3.14 so với 2.14); cả 9 file JPG nằm trong khoảng 1.95 đến 2.29 s.

Async chia theo loại tài liệu:

| Loại | n | Mean (s) | Median (s) |
|---|---|---|---|
| employment-contract | 3 | 13.18 | 9.80 |
| lease-agreement | 4 | 6.27 | 5.56 |
| sale-contract | 3 | 5.01 | 4.87 |

`employment-contract-01.pdf` kéo mean của employment-contract lên: file này 22.31 s, cần 16 lần GetDocumentAnalysis, 15 lần chờ 1 giây và 5.90 s trong các lần gọi Get. Chín file async còn lại nằm trong khoảng 4.84 đến 9.80 s. `lease-agreement-01.pdf` có 3 trang nhưng xong trong 5.32 s, thấp hơn `lease-agreement-04.pdf` (2 trang, 8.69 s), nên số trang không quyết định latency async khi số lần poll thay đổi theo job.

## Phân tích 6 slot sai

| File | Field / alias | Ground truth | Textract trả về | Confidence | Đường gọi |
|---|---|---|---|---|---|
| employment-contract-01.pdf | salary_payment_date | Day 4 of each month | Day 4 | 62.0 | async, trang 2 |
| employment-contract-02.pdf | salary_payment_date | Day 6 of each month | Day 6 | 60.0 | async, trang 2 |
| employment-contract-03.pdf | salary_payment_date | Day 6 of each month | Day 6 | 60.0 | async, trang 2 |
| lease-agreement-01.pdf | rent_payment_date | Day 5 of each month | Day 5 | 74.0 | async, trang 2 |
| lease-agreement-04.pdf | rent_payment_date | Day 3 of each month | Day 3 | 54.0 | async, trang 2 |
| sale-contract-01.pdf | seller_address / address | 389 Cach Mang Thang Tam, District 1, Ho Chi Minh City | 144 Phan Xich Long, Thu Duc City, Ho Chi Minh City | 94.0 | async, trả về từ trang 2, GT ở trang 1 |

Năm slot đầu bị cắt cụt đáp án: raw LINE ở trang 2 có nguyên câu ("Salary payment date: Day 4 of each month", "Rent payment date: Day 5 of each month", "Rent payment date: Day 3 of each month"), còn phần Text của QUERY_RESULT chỉ có ba chữ "Day N". Scorer so đúng ba chữ đó với GT nên chấm Sai, không có điểm một phần. Cả năm slot đều có confidence dưới 80. Chữ trong tài liệu được đọc đúng; Textract chỉ trả về phần đáp án ngắn hơn câu.

Slot `sale-contract-01.pdf` / `seller_address` thuộc nhóm alias có nhiều kết quả: query "What is the seller address?" với `Pages: ["*"]` nhận hai câu trả lời, trang 1 confidence 87.0 mang đúng giá trị GT, trang 2 confidence 94.0 mang địa chỉ giao hàng ("Delivery address: 144 Phan Xich Long, Thu Duc City, Ho Chi Minh City" trong raw là dòng địa chỉ giao hàng). Quy tắc 6.1.7 lấy confidence cao nhất nên chọn câu trang 2, chấm Sai dù câu trang 1 đã đúng. Đây là slot duy nhất trong 6 slot sai có confidence từ 80 trở lên.

## Phân tích 6 slot trống

Cả 6 slot trống đều gọi sync, câu trả lời null và không có QUERY_RESULT hay quan hệ ANSWER cho query đó; file không được gọi lại.

Ba slot `payment-request-01.pdf`, `payment-request-02.jpg`, `payment-request-03.jpg` / `full_name`: query "Who is the payment made to?". Raw `payment-request-01.pdf` có 8 block QUERY và 7 block QUERY_RESULT; query full_name không có kết quả. Dòng LINE "Full name: Daniel Moore" nằm dưới mục REQUESTER, đúng giá trị GT của `payment-request-01.pdf`, nhưng Textract không nối query với dòng này.

Ba slot `transfer-request-01.jpg`, `transfer-request-02.jpg`, `transfer-request-03.jpg` / `start_date`: query "When should the transfer take effect?". Raw `transfer-request-01.jpg` có 8 QUERY và 7 QUERY_RESULT; dòng "Start date: 10/16/2026" có trong LINE và là GT, còn ngày 08/17/2026 mà Textract trả về thuộc query `application_date`. Query start_date không nhận được QUERY_RESULT nào.

Cả hai nhóm đều có giá trị GT nằm rõ trong text LINE của ảnh và PDF, nên phần trống đến từ việc Textract QUERIES không gán query vào dòng chứa đáp án. Theo protocol, slot được ghi Trống, không retry, không tính là Sai.

## Quy tắc chọn khi một alias có nhiều kết quả

Trong 10 file async, 17 cặp (file, alias) có nhiều hơn một QUERY_RESULT. 14 cặp có nội dung các kết quả khác nhau; 3 cặp còn lại trùng text. Với quy tắc 6.1.7 hiện tại (confidence cao nhất, hoà thì trang nhỏ nhất), 13 trong 14 cặp khác nội dung cho kết quả đúng; cặp sai là `sale-contract-01.pdf` / `SELLER_ADDRESS` nói trên.

Nếu thay bằng quy tắc lấy trang nhỏ nhất, async còn 139 đúng và 12 sai; toàn bộ 30 file thành 301/319 (94.4%) accuracy và 301/313 (96.2%) đúng trên đã trả lời. Tám slot đổi kết quả: ba `CONTRACT_TYPE` và ba `START_DATE` của employment-contract-01, -02, -03 chuyển từ đúng sang sai (trang 1 trả "EMPLOYMENT AGREEMENT" và ngày ký thay vì loại hợp đồng và ngày bắt đầu), `sale-contract-02.pdf` / `DELIVERY_ADDRESS` chuyển từ đúng sang sai, và `sale-contract-01.pdf` / `SELLER_ADDRESS` chuyển từ sai sang đúng. Quy tắc theo confidence phù hợp hơn với cách Textract trả kết quả theo trang khi gửi `Pages: ["*"]`.

## Kịch bản lỗi

| Kịch bản | File đầu vào | API | Query | Mã lỗi | HTTP | Thông điệp | Số lần gọi |
|---|---|---|---|---|---|---|---|
| bad_format_txt | not-a-document.txt (45 byte) | AnalyzeDocument | 1 | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 |
| bad_format_fake_pdf | fake-document.pdf (61 byte) | AnalyzeDocument | 1 | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 |
| empty_file | empty-file.pdf (0 byte) | AnalyzeDocument | 1 | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 |
| sync_multipage | synthetic-2page.pdf (1675 byte) | AnalyzeDocument | 1 | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 |
| query_limit_sync | synthetic-1page.pdf (1069 byte) | AnalyzeDocument | 16 | InvalidParameterException | 400 | Number of queries exceeds limit. | 1 |
| query_limit_async | synthetic-2page.pdf (1675 byte) | StartDocumentAnalysis | 31 | JobFailed |  | INVALID_REQUEST_PARAMETER | 3 |

File đầu vào nằm ở `evidence/w4/sv1/error-inputs/`, tạo ngoài `samples/`, không tính vào 30 file, bảng latency hay accuracy/coverage. Mỗi kịch bản gọi một lần, không retry.

Bốn kịch bản file và định dạng (txt, PDF giả, file rỗng, PDF 2 trang gửi sync) trả cùng một lỗi UnsupportedDocumentException HTTP 400 với cùng thông điệp. Với AnalyzeDocument, PDF 2 trang không phân biệt được với file sai định dạng qua mã lỗi; thông điệp không nói số trang. Giới hạn query sync là 15 query mỗi trang: gửi 16 query bị từ chối ngay bằng InvalidParameterException HTTP 400. Giới hạn query async là 30 query mỗi trang: gửi 31 query thì StartDocumentAnalysis nhận request và trả job id, sau đó job chuyển FAILED với INVALID_REQUEST_PARAMETER; lỗi này không có HTTP status, client phải poll mới biết. Job async lỗi dùng 3 lần gọi (1 Start, 2 Get).

Lượt chạy đầu của `error_scenarios.py` bị misfire ở 4 kịch bản đầu vì gửi 0 query: FeatureTypes QUERIES đòi hỏi QueriesConfig, Textract trả InvalidParameterException HTTP 400 "QueriesConfig must be used with QUERIES FeatureType." cho cả 4 file. Bảng misfire giữ ở `benchmark/results/queries-error-scenarios-misfire.csv`. Script được sửa để gửi kèm 1 query hợp lệ cho 4 kịch bản file (2 kịch bản giới hạn vẫn gửi 16 và 31 query) rồi chạy lại; bảng hợp lệ ở `benchmark/results/queries-error-scenarios.csv`. Hai lượt cộng lại 16 lần gọi Textract cho kịch bản lỗi.

## Tải thử nhỏ

Một vòng, 5 request sync đồng thời (concurrency 5) trên 5 file 1 trang lấy từ 30 file, chạy lúc 12:06:01.894Z đến 12:06:06.513Z ngày 2026-12-30, region us-east-1. Wall time 4.61 s, 5/5 thành công với HTTP 200, 0 lỗi, 0 throttle, lý do dừng "hoan tat mot vong".

| File | Query | Latency đồng thời (s) | Latency đo tuần tự cùng file (s) | Tỉ lệ |
|---|---|---|---|---|
| leave-application-02.pdf | 9 | 3.79 | 2.89 | 1.31 |
| payment-request-01.pdf | 8 | 3.53 | 2.75 | 1.28 |
| service-contract-01.pdf | 11 | 4.61 | 3.30 | 1.40 |
| staff-id-replacement-02.pdf | 7 | 3.54 | 3.04 | 1.17 |
| student-confirmation-01.pdf | 7 | 3.66 | 3.48 | 1.05 |

Tổng latency tuần tự của 5 file này là 15.45 s; lúc chạy đồng thời, tổng latency từng request là 19.13 s và wall time của cả vòng là 4.61 s. Cả 5 request đều chậm hơn lần đo tuần tự của chính nó, từ 1.05 đến 1.40 lần. Đây là một vòng nhỏ, chỉ mô tả, không ngoại suy và không dùng làm số liệu benchmark chính. Script dừng ngay khi gặp ThrottlingException hoặc HTTP 429; lượt này không gặp throttle nên không có lần dừng nào ngoài việc hết vòng.

## Số lần gọi Textract

Lượt benchmark 30 file: 86 lần gọi. Tải thử: 5 lần. Kịch bản lỗi: 16 lần (8 lượt misfire và 8 lượt hợp lệ). Tổng các lượt ghi lại là 107 lần gọi, chưa kể một job async của lượt chạy lỗi đầu tiên nói ở dưới. Không gặp ThrottlingException hay HTTP 429 trong cả quá trình đo.

## Giới hạn

30 mẫu tổng hợp tiếng Anh, 9 loại tài liệu, mỗi loại 3 đến 4 file. Một region, một tài khoản, một khoảng thời gian đo. Đo qua SDK gọi trực tiếp Textract, không có độ trễ của API Gateway và Lambda. Latency phụ thuộc mạng phía client. Async poll cố định 1 giây nên số async có sai số tới 1 giây. PDF 1 trang gọi sync khác định tuyến backend (mọi PDF sang async). Async benchmark gửi `Pages: ["*"]`, backend hiện không gửi. Confidence FORMS chưa đo. Ground truth đối chiếu tự động một phần và rà bằng mắt. n = 30, kết quả mô tả, không kiểm định giả thuyết và không ngoại suy.

## Chạy lại

Chạy tuần tự trên máy có credentials còn hạn:

```
python benchmark/run_queries.py --region us-east-1
python benchmark/score.py
python benchmark/error_scenarios.py --region us-east-1
python benchmark/load_test.py --region us-east-1
python -m pytest -q benchmark/test_score.py benchmark/test_plan.py
```

`run_queries.py --dry-run` in danh sách 30 file và số query, không gọi API. `score.py` chỉ đọc raw local, không gọi Textract, nên sửa công thức chấm rồi chấm lại được mà không tốn quota. `load_test.py` chỉ chạy sau khi 30 file đã đo xong.

## Sai sót trong lượt đo

- Lần chạy `run_queries.py` đầu tiên dừng giữa lượt sau khi job async của `employment-contract-01.pdf` xong, lỗi `KeyError: 'input_s3_key'` trong `build_raw`. Đã sửa thành `item["s3_input_key"]` (commit 53eff32) rồi chạy lại. Lượt lỗi đã Start 1 job async và poll job đó; không giữ raw, timing hay dòng timing nào; số lần gọi của lượt lỗi không đếm được và không nằm trong 86.
- Upload raw `lease-agreement-02.pdf` lên S3 bị ConnectionClosedError. Raw local còn nguyên, đã upload tay lên `s3://idp-docs-382009256711/benchmark/raw/queries/lease-agreement-02.pdf.json`. Dòng timing của file này để trống `raw_s3_key`; scorer đọc raw local nên kết quả chấm không bị ảnh hưởng.
- Lượt kịch bản lỗi đầu bị misfire và giữ nguyên bảng misfire làm bằng chứng; tổng 16 lần gọi cho kịch bản lỗi như đã nêu.
- Block QUERY của sync không có trường Page, nên cột `page` trong `benchmark/results/queries-slots.csv` bằng 0 cho 168 slot sync. Bảng theo trang dùng `gt_page`; các phân tích trang trong bài cũng dựa trên trang của ground truth.
- Slot excluded `lease-agreement-01.pdf` / `lessee_address`: query vẫn nhận câu trả lời trên trang 1 với confidence 96.0 ("220 Cach Mang Thang Tam Street, District 10, Ho Chi Minh City", địa chỉ lessor). Slot không được chấm vì GT không có đáp án cho lessee_address.
- Thứ tự thời gian các lượt: benchmark sync xong lúc 11:59:38Z; kịch bản lỗi misfire 12:00:50Z đến 12:00:58Z; tải thử 12:06:01Z đến 12:06:06Z; kịch bản lỗi hợp lệ 12:07:32Z đến 12:07:42Z.

## Bằng chứng

- `benchmark/results/queries-summary.md`: bảng tổng hợp do scorer sinh.
- `benchmark/results/queries-slots.csv`: 319 slot kèm nhãn, confidence, trang, latency.
- `benchmark/results/queries-excluded.csv`: 1 slot excluded.
- `benchmark/results/queries-timing.csv`: 30 dòng thời gian, số lần gọi, số lần poll.
- `benchmark/results/queries-load-test.csv`, `benchmark/results/queries-load-test-summary.json`: tải thử.
- `benchmark/results/queries-error-scenarios.csv`, `benchmark/results/queries-error-scenarios-misfire.csv`: 6 kịch bản lỗi, hai lượt.
- `evidence/w4/sv1/raw/queries/`: raw 30 file.
- `evidence/w4/sv1/error-inputs/`: 5 file đầu vào kịch bản lỗi.
- `s3://idp-docs-382009256711/benchmark/raw/queries/` và `s3://idp-docs-382009256711/benchmark/inputs/queries/`: bản trên S3, mỗi prefix 30 object.
