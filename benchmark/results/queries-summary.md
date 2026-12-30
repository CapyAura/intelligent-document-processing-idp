# Kết quả đo Queries (Task 2, Tuần 4)

320 slot cấu hình, 1 excluded, 319 chấm được

Ngày chấm: 2026-12-30T12:08:11.120Z (UTC). Raw: 30/30 file.

## Tổng quan

- Accuracy: 307/319 (96.2%)
- Coverage: 313/319 (98.1%)
- Đúng/đã trả lời: 307/313 (98.1%)
- Đúng 307, Sai 6, Trống 6 trên 319 slot chấm được.

Accuracy = đúng / slot chấm được; Coverage = đã trả lời / slot chấm được; Đúng/đã trả lời = đúng / (đúng + sai); Trống = không có đáp án. Phần trăm 1 chữ số thập phân, luôn kèm tử/mẫu.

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
| **Tổng** | 30 | 319 | 307 | 6 | 6 | 313 | 307/319 (96.2%) | 313/319 (98.1%) | 307/313 (98.1%) |

## Theo định dạng

| Định dạng | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| PDF (21 file) | 249 | 242 | 6 | 1 | 242/249 (97.2%) | 248/249 (99.6%) |
| JPG (9 file) | 70 | 65 | 0 | 5 | 65/70 (92.9%) | 65/70 (92.9%) |

## Theo số trang (theo trang của slot trong ground truth)

| Trang | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Trang 1 (266 slot) | 266 | 259 | 1 | 6 | 259/266 (97.4%) | 260/266 (97.7%) |
| Trang 2 (53 slot) | 53 | 48 | 5 | 0 | 48/53 (90.6%) | 53/53 (100.0%) |

Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20), sale-contract (12).

## Theo đường gọi

| Kịch bản | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Sync, 1 trang (Queries) | 168 | 162 | 0 | 6 | 162/168 (96.4%) | 162/168 (96.4%) |
| Async, nhiều trang (Queries) | 151 | 145 | 6 | 0 | 145/151 (96.0%) | 151/151 (100.0%) |

Ghi chú định tuyến: backend hiện định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38). Benchmark chia theo số trang, PDF 1 trang gọi sync; dòng "Sync, 1 trang (Queries)" là số liệu benchmark, không phải đường đi hiện tại của ứng dụng với PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai.

## Theo field

| Field | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| academic_year | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| account_number | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| address | 24 | 23 | 1 | 0 | 23/24 (95.8%) | 24/24 (100.0%) |
| amount | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| application_date | 10 | 10 | 0 | 0 | 10/10 (100.0%) | 10/10 (100.0%) |
| authorized_representative | 21 | 21 | 0 | 0 | 21/21 (100.0%) | 21/21 (100.0%) |
| business_name | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| class | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| company_name | 17 | 17 | 0 | 0 | 17/17 (100.0%) | 17/17 (100.0%) |
| contract_number | 10 | 10 | 0 | 0 | 10/10 (100.0%) | 10/10 (100.0%) |
| contract_term | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| contract_type | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| current_department | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| current_position | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| date_of_birth | 16 | 16 | 0 | 0 | 16/16 (100.0%) | 16/16 (100.0%) |
| date_prepared | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| delivery_address | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| delivery_date | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| department | 10 | 10 | 0 | 0 | 10/10 (100.0%) | 10/10 (100.0%) |
| deposit | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| description | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| end_date | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| faculty | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| full_name | 23 | 20 | 0 | 3 | 20/23 (87.0%) | 20/23 (87.0%) |
| id_number | 14 | 14 | 0 | 0 | 14/14 (100.0%) | 14/14 (100.0%) |
| issue_date | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| job_title | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| leave_start_date | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| monthly_rent | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| monthly_salary | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| number_of_leave_days | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| payment_date | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| payment_method | 6 | 6 | 0 | 0 | 6/6 (100.0%) | 6/6 (100.0%) |
| permanent_address | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| phone | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| phone_number | 7 | 7 | 0 | 0 | 7/7 (100.0%) | 7/7 (100.0%) |
| position | 7 | 7 | 0 | 0 | 7/7 (100.0%) | 7/7 (100.0%) |
| probation_period | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| reason | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| rent_payment_date | 4 | 2 | 2 | 0 | 2/4 (50.0%) | 4/4 (100.0%) |
| requested_department | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| salary_payment_date | 3 | 0 | 3 | 0 | 0/3 (0.0%) | 3/3 (100.0%) |
| signing_date | 10 | 10 | 0 | 0 | 10/10 (100.0%) | 10/10 (100.0%) |
| start_date | 10 | 7 | 0 | 3 | 7/10 (70.0%) | 7/10 (70.0%) |
| student_id | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| tax_id | 21 | 21 | 0 | 0 | 21/21 (100.0%) | 21/21 (100.0%) |
| total_contract_value | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| total_goods_value | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| voucher_number | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| workplace | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |

## Slot không chấm được (excluded)

| File | Alias | Lần xuất hiện | Field | Trang | Lý do |
|---|---|---|---|---|---|
| lease-agreement-01.pdf | lessee_address | 2 | address |  | GT chỉ có một dòng address (lessor); mẫu không có dòng địa chỉ lessee nên không có đáp án chuẩn cho lessee_address |

1 slot excluded, không nằm trong correct/wrong/blank và không nằm trong 319.

## Theo feature

| Feature | Trạng thái | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|---|
| QUERIES | đã đo | 319 | 307 | 6 | 6 | 307/319 (96.2%) | 313/319 (98.1%) |
| FORMS | chưa đo (Task 3) | - | - | - | - | - | - |

FORMS: không so sánh được ngay lúc này vì Task 3 chưa đo; bảng so sánh Queries với FORMS điền ở Task 3, không đoán số.

## Confidence

Phạm vi: slot đã trả lời và đã chấm có confidence khác null; slot Trống không có confidence và không tính vào đây.

| Chỉ số | Giá trị |
|---|---|
| n (slot có confidence) | 313 |
| Slot đã trả lời nhưng thiếu confidence | 0 |
| Mean confidence nhóm Đúng | 96.64 (n = 307) |
| Median confidence nhóm Đúng | 99.00 (n = 307) |
| Mean confidence nhóm Sai | 67.33 (n = 6) |
| Median confidence nhóm Sai | 61.00 (n = 6) |
| false_high_rate (Sai có confidence ≥ 80 / tổng Sai đã trả lời) | 1/6 (16.7%) |
| missed_low_rate (Đúng có confidence < 80 / tổng Đúng đã trả lời) | 8/307 (2.6%) |
| Mean confidence mọi slot đã trả lời | 96.08 (n = 313) |
| Median confidence mọi slot đã trả lời | 99.00 (n = 313) |
| Min confidence | 51.00 |
| Max confidence | 100.00 |

Ngưỡng 80 lấy từ LOW_CONFIDENCE_THRESHOLD (src/backend/handler.py:30) và docs/architecture/api-contract.md:224. Nhóm rỗng ghi "-", không ghi 0.

Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế.

## Latency

| Feature | Kịch bản | n | Mean (s) | Median (s) | Min (s) | Max (s) | File có số đo | Thời điểm đo (UTC) | Region |
|---|---|---|---|---|---|---|---|---|---|
| QUERIES | Sync, 1 trang (Queries) | 20 | 2.69 | 2.59 | 1.95 | 3.92 | 20/20 | 2026-12-30T11:58:04.765Z .. 2026-12-30T11:59:38.235Z | us-east-1 |
| QUERIES | Async, nhiều trang (Queries) | 10 | 7.97 | 5.57 | 4.84 | 22.31 | 10/10 | 2026-12-30T11:56:45.006Z .. 2026-12-30T11:58:43.337Z | us-east-1 |
| FORMS | Sync, 1 trang (FORMS) | - | - | - | - | - | - | - | - |
| FORMS | Async, nhiều trang (FORMS) | - | - | - | - | - | - | - | - |

Thời gian đo bằng time.perf_counter() chỉ quanh lời gọi API: sync từ trước AnalyzeDocument tới khi nhận đủ response; async từ trước StartDocumentAnalysis tới khi JobStatus = SUCCEEDED và lấy đủ mọi trang NextToken. Không tính đọc file, upload S3, tạo SDK client, thời gian chờ mạng phía client. Async poll cách nhau cố định 1 giây nên độ phân giải latency async là 1 giây. Mỗi file gọi đúng một lần, không retry; file lỗi đếm riêng và không vào bảng này. Probe (nếu có) không tính.

Ghi chú định tuyến: backend định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38); số liệu trên chia theo số trang, không theo đường đi của ứng dụng.

### File lỗi trong lượt đo

Không có file lỗi trong lượt đo.

## Kịch bản lỗi

| Kịch bản | File đầu vào | API | Mã lỗi | HTTP | Thông điệp | Số lần gọi | Kết quả |
|---|---|---|---|---|---|---|---|
| bad_format_txt | not-a-document.txt | AnalyzeDocument | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 | error |
| bad_format_fake_pdf | fake-document.pdf | AnalyzeDocument | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 | error |
| empty_file | empty-file.pdf | AnalyzeDocument | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 | error |
| sync_multipage | synthetic-2page.pdf | AnalyzeDocument | UnsupportedDocumentException | 400 | Request has unsupported document format | 1 | error |
| query_limit_sync | synthetic-1page.pdf | AnalyzeDocument | InvalidParameterException | 400 | Number of queries exceeds limit. | 1 | error |
| query_limit_async | synthetic-2page.pdf | StartDocumentAnalysis | JobFailed |  | INVALID_REQUEST_PARAMETER | 3 | error |

File đầu vào kịch bản lỗi tạo ngoài samples/; không tính vào 30 file, latency hay accuracy/coverage. Mỗi kịch bản gọi một lần, không retry.

## Tải thử nhỏ

Một vòng, 5 request đồng thời (concurrency 5), region us-east-1, wall time 4.61 s, thành công 5, lỗi 0, throttle 0, lý do dừng: hoan tat mot vong.

| STT | File | Latency (s) | Trạng thái | Mã lỗi | Thông điệp |
|---|---|---|---|---|---|
| 1 | leave-application-02.pdf | 3.79 | ok |  |  |
| 2 | payment-request-01.pdf | 3.53 | ok |  |  |
| 3 | service-contract-01.pdf | 4.61 | ok |  |  |
| 4 | staff-id-replacement-02.pdf | 3.54 | ok |  |  |
| 5 | student-confirmation-01.pdf | 3.66 | ok |  |  |

Tải thử chỉ mô tả một vòng nhỏ, không ngoại suy, không dùng làm số liệu benchmark chính. Gặp ThrottlingException/HTTP 429 là dừng ngay, không retry.

## parse_warnings

Không có parse_warnings.

## Giới hạn

30 mẫu tổng hợp tiếng Anh, một region, một tài khoản; đo qua SDK gọi trực tiếp Textract (không qua API Gateway/Lambda); latency phụ thuộc mạng client; async poll 1 giây; PDF 1 trang gọi sync khác định tuyến backend; confidence của FORMS chưa đo.

