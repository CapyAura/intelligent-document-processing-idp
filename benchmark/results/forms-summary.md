# Kết quả đo FORMS (Task 3, Tuần 4)

320 slot cấu hình, 1 excluded, 319 chấm được

Ngày chấm: 2026-12-31T07:13:25.484Z (UTC). Raw: 30/30 file.

## Tổng quan

- Accuracy: 319/319 (100.0%)
- Coverage: 319/319 (100.0%)
- Đúng/đã trả lời: 319/319 (100.0%)
- Đúng 319, Sai 0, Trống 0 trên 319 slot chấm được.

Accuracy = đúng / slot chấm được; Coverage = đã trả lời / slot chấm được; Đúng/đã trả lời = đúng / (đúng + sai). Phần trăm 1 chữ số thập phân, luôn kèm tử/mẫu.

Đã trả lời (mục 7.4) = slot scorable có cặp KEY-VALUE map đúng field và value không rỗng sau chuẩn hoá. Trống = không có cặp nào sau bước ghép mục 7.3 hoặc value rỗng sau chuẩn hoá. unmapped_keys, extra_pairs, KEY không VALUE, VALUE không KEY nằm ở bảng riêng và không vào tử/mẫu accuracy/coverage.

## So sánh Queries và FORMS

Cùng 30 file mẫu và cùng ground truth `benchmark/gt-aligned.csv` (320 slot cấu hình, 1 excluded, 319 chấm được). Queries đo ở Task 2, FORMS đo ở Task 3; thời điểm đo và region ghi ở mục Latency. Cột Queries tính lại từ `queries-slots.csv` và `queries-timing.csv` trong thư mục kết quả.

| Chỉ số | Công thức | Queries | FORMS |
|---|---|---|---|
| Slot chấm được | Số slot scorable của gt-aligned trong phần đã chấm | 319 | 319 |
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
| **Tổng** | 30 | 319 | 319 | 0 | 0 | 319 | 319/319 (100.0%) | 319/319 (100.0%) | 319/319 (100.0%) |

## Theo định dạng

| Định dạng | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| PDF (21 file) | 249 | 249 | 0 | 0 | 249/249 (100.0%) | 249/249 (100.0%) |
| JPG (9 file) | 70 | 70 | 0 | 0 | 70/70 (100.0%) | 70/70 (100.0%) |

## Theo số trang (theo trang của slot trong ground truth)

| Trang | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Trang 1 (266 slot) | 266 | 266 | 0 | 0 | 266/266 (100.0%) | 266/266 (100.0%) |
| Trang 2 (53 slot) | 53 | 53 | 0 | 0 | 53/53 (100.0%) | 53/53 (100.0%) |

Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20), sale-contract (12).

## Theo đường gọi

| Đường gọi | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| Sync, 1 trang (FORMS) | 168 | 168 | 0 | 0 | 168/168 (100.0%) | 168/168 (100.0%) |
| Async, nhiều trang (FORMS) | 151 | 151 | 0 | 0 | 151/151 (100.0%) | 151/151 (100.0%) |
| Không rõ đường gọi (raw không ghi route) | 0 | 0 | 0 | 0 | 0/0 (-) | 0/0 (-) |

Ghi chú định tuyến: backend hiện định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38). Benchmark chia theo số trang, PDF 1 trang gọi sync; dòng "Sync, 1 trang" của PDF trong bảng là số liệu của benchmark, không phải đường đi hiện tại của ứng dụng với PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai.

## Theo field

| Field | Slot | Đúng | Sai | Trống | Accuracy | Coverage |
|---|---|---|---|---|---|---|
| academic_year | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| account_number | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| address | 24 | 24 | 0 | 0 | 24/24 (100.0%) | 24/24 (100.0%) |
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
| full_name | 23 | 23 | 0 | 0 | 23/23 (100.0%) | 23/23 (100.0%) |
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
| rent_payment_date | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| requested_department | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| salary_payment_date | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| signing_date | 10 | 10 | 0 | 0 | 10/10 (100.0%) | 10/10 (100.0%) |
| start_date | 10 | 10 | 0 | 0 | 10/10 (100.0%) | 10/10 (100.0%) |
| student_id | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| tax_id | 21 | 21 | 0 | 0 | 21/21 (100.0%) | 21/21 (100.0%) |
| total_contract_value | 4 | 4 | 0 | 0 | 4/4 (100.0%) | 4/4 (100.0%) |
| total_goods_value | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| voucher_number | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |
| workplace | 3 | 3 | 0 | 0 | 3/3 (100.0%) | 3/3 (100.0%) |

## Theo feature

| Feature | Trạng thái | Slot | Đúng | Sai | Trống | Đã trả lời | Accuracy | Coverage |
|---|---|---|---|---|---|---|---|---|
| QUERIES | đã đo (Task 2) | 319 | 307 | 6 | 6 | 313 | 307/319 (96.2%) | 313/319 (98.1%) |
| FORMS | đã đo (Task 3) | 319 | 319 | 0 | 0 | 319 | 319/319 (100.0%) | 319/319 (100.0%) |

## Cặp ghép theo thứ tự (pair_source = order)

Tổng 319 cặp ghép với slot: 319 cặp khớp chính xác (pair_source = exact), 0 cặp ghép theo thứ tự (pair_source = order). File ghép đầy đủ: benchmark/forms-pairs.csv. Mục 7.3 yêu cầu rà tay mọi cặp pair_source = order; bảng dưới liệt kê các cặp đó cùng giá trị ground truth của slot.

Không có cặp nào phải ghép theo thứ tự.

## unmapped_keys

| File | Loại | Trang | Block | Key raw | Key chuẩn hoá | Value raw | Key conf | Value conf | Lý do | Field theo bảng |
|---|---|---|---|---|---|---|---|---|---|---|
| employment-contract-01.pdf | employment-contract | 2 | 02fbf5bd-6a1e-4b6e-a6c9-4d327b269aec | ARTICLE 3. EMPLOYEE OBLIGATIONS | article 3. employee obligations | The employee shall complete the assigned work, follow the internal labour rules and comply with the employer's safety regulations. | 71.70 | 71.70 | key_not_in_map |  |
| employment-contract-01.pdf | employment-contract | 2 | f3c33cef-1212-4934-a3cd-bc0b3cc2d9fc | EMPLOYEE (Sign and print full name) | employee (sign and print full name) |  | 99.34 | 99.34 | key_not_in_map |  |
| employment-contract-01.pdf | employment-contract | 2 | 584ad364-473f-4467-89c2-379764500efb | EMPLOYER (Sign and print full name) | employer (sign and print full name) |  | 45.90 | 45.90 | key_not_in_map |  |
| employment-contract-02.pdf | employment-contract | 2 | bf4bb10d-56fe-4bd4-90de-652997bb6b53 | ARTICLE 3. EMPLOYEE OBLIGATIONS | article 3. employee obligations | The employee shall complete the assigned work, follow the internal labour rules and comply with the employer's safety regulations. | 73.29 | 73.29 | key_not_in_map |  |
| employment-contract-02.pdf | employment-contract | 2 | abc2b120-884f-4d6d-a8ee-482a2cb795b7 | EMPLOYEE (Sign and print full name) | employee (sign and print full name) |  | 99.56 | 99.56 | key_not_in_map |  |
| employment-contract-02.pdf | employment-contract | 2 | 4b6e78e6-55cb-49f1-b889-661babeb0e11 | EMPLOYER (Sign and print full name) | employer (sign and print full name) |  | 45.20 | 45.20 | key_not_in_map |  |
| employment-contract-03.pdf | employment-contract | 2 | cb0588e0-4c4b-4c69-800b-f0a4c1ba290b | EMPLOYEE (Sign and print full name) | employee (sign and print full name) |  | 99.47 | 99.47 | key_not_in_map |  |
| employment-contract-03.pdf | employment-contract | 2 | 2f11eae3-432f-44da-ab6d-34c6d189ce03 | EMPLOYER (Sign and print full name) | employer (sign and print full name) |  | 46.45 | 46.45 | key_not_in_map |  |
| lease-agreement-01.pdf | lease-agreement | 1 | b3305d18-13d6-4386-b690-9901ee741978 | ARTICLE 1. LEASED PREMISES | article 1. leased premises | The lessor agrees to let the lessee use the ground floor at the above address, with an area of 45 square meters, for a lease term of 24 months. | 72.06 | 72.06 | key_not_in_map |  |
| lease-agreement-01.pdf | lease-agreement | 3 | b6c9e9fc-d992-4a72-a461-ce4b6f85f342 | ARTICLE 5. TERMINATION | article 5. termination | This agreement terminates if either party breaches its obligations and fails to remedy the breach within 15 days of receiving written notice. | 45.59 | 45.59 | key_not_in_map |  |
| lease-agreement-01.pdf | lease-agreement | 3 | aee0dd88-e88d-42be-b92a-133c25344c92 | LESSOR | lessor |  | 76.11 | 76.11 | key_not_in_map |  |
| lease-agreement-01.pdf | lease-agreement | 3 | 936bcad6-7052-430f-9241-8e9f188e658b | LESSEE (Sign and print full name) | lessee (sign and print full name) |  | 92.81 | 92.81 | key_not_in_map |  |
| lease-agreement-01.pdf | lease-agreement | 3 | 38c83182-e9b5-4395-bae7-1a60f4ebb0f2 | (Sign and print full name) | (sign and print full name) |  | 94.00 | 94.00 | key_not_in_map |  |
| lease-agreement-02.pdf | lease-agreement | 1 | d8114f1f-6906-4afc-b5f0-6438535083f1 | ARTICLE 1. LEASED PREMISES | article 1. leased premises | the premises at the above address, with an area of 95 square meters, for a lease term of 12 months. | 87.98 | 87.98 | key_not_in_map |  |
| lease-agreement-02.pdf | lease-agreement | 1 | 22927c15-19df-4698-bbea-2100dfc3a044 | The lessor agrees to let the lessee use | the lessor agrees to let the lessee use |  | 67.25 | 67.25 | key_not_in_map |  |
| lease-agreement-02.pdf | lease-agreement | 2 | 1a4d290c-6fd9-474a-8696-681a3633e766 | LESSEE | lessee |  | 81.32 | 81.32 | key_not_in_map |  |
| lease-agreement-02.pdf | lease-agreement | 2 | 2e4f7c1a-80b3-4ecb-b799-44d35ad75b15 | LESSOR | lessor |  | 80.00 | 80.00 | key_not_in_map |  |
| lease-agreement-02.pdf | lease-agreement | 2 | 6f6dc50d-b82e-45f2-b209-0dc89f16c1ef | (Sign and print full name) | (sign and print full name) |  | 96.24 | 96.24 | key_not_in_map |  |
| lease-agreement-02.pdf | lease-agreement | 2 | 65330e45-f94b-4ea8-8e72-ae0bad9060c2 | (Sign and print full name) | (sign and print full name) |  | 95.06 | 95.06 | key_not_in_map |  |
| lease-agreement-03.pdf | lease-agreement | 1 | 31aa6b0b-3a69-40dc-9439-dc08aa213fdc | ARTICLE 1. LEASED PREMISES | article 1. leased premises | the premises at the above address, with an area of 60 square meters, | 87.50 | 87.50 | key_not_in_map |  |
| lease-agreement-03.pdf | lease-agreement | 1 | dd6d68e1-2588-409f-b32b-103c24cdea10 | The lessor agrees to let the lessee use for a lease term of 36 months. | the lessor agrees to let the lessee use for a lease term of 36 months. |  | 42.95 | 42.95 | key_not_in_map |  |
| lease-agreement-03.pdf | lease-agreement | 2 | 971f78fa-619c-4af9-938f-9a1fada50719 | LESSEE | lessee |  | 81.37 | 81.37 | key_not_in_map |  |
| lease-agreement-03.pdf | lease-agreement | 2 | 983902d3-7cd0-4bdf-91c3-83a984791f9a | LESSOR | lessor |  | 80.00 | 80.00 | key_not_in_map |  |
| lease-agreement-03.pdf | lease-agreement | 2 | 082802d6-2aa9-487c-bf7f-c80598b9fa0e | (Sign and print full name) | (sign and print full name) |  | 91.40 | 91.40 | key_not_in_map |  |
| lease-agreement-03.pdf | lease-agreement | 2 | 56c68482-f954-4fa0-aa09-ffdef9841360 | (Sign and print full name) | (sign and print full name) |  | 91.26 | 91.26 | key_not_in_map |  |
| lease-agreement-04.pdf | lease-agreement | 1 | 9e026bfb-2279-422f-9b53-16fda33e72e8 | ARTICLE 1. LEASED PREMISES | article 1. leased premises | The lessor agrees to let the lessee use the premises at the above address, with an area of 104 square meters, for a lease term of 24 months. | 88.93 | 88.93 | key_not_in_map |  |
| lease-agreement-04.pdf | lease-agreement | 2 | 4fcdfe72-1784-46ab-8334-20958eeedc42 | LESSEE | lessee |  | 80.00 | 80.00 | key_not_in_map |  |
| lease-agreement-04.pdf | lease-agreement | 2 | cc82957c-51ca-46ae-9c55-c61b397a198e | LESSOR | lessor |  | 59.88 | 59.88 | key_not_in_map |  |
| lease-agreement-04.pdf | lease-agreement | 2 | 2431142d-77fc-47b5-bbe2-c0434257e144 | (Sign and print full name) | (sign and print full name) |  | 95.03 | 95.03 | key_not_in_map |  |
| lease-agreement-04.pdf | lease-agreement | 2 | e99424f3-2622-4264-9091-34b50329bc1f | (Sign and print full name) | (sign and print full name) |  | 94.38 | 94.38 | key_not_in_map |  |
| leave-application-01.jpg | leave-application | 0 | d5af5b55-b03e-4fbf-9560-1d11011eb775 | To: | to | Board of Directors and Human Resources Department | 92.82 | 92.82 | key_not_in_map |  |
| leave-application-01.jpg | leave-application | 0 | 0409692b-1e1a-43b6-993e-59c6b430f2dd | (Sign and print full name) | (sign and print full name) | Applicant | 45.43 | 45.43 | key_not_in_map |  |
| leave-application-02.pdf | leave-application | 0 | 362daca5-576e-4908-9fa1-529072a03748 | To: | to | Board of Directors and Human Resources Department | 92.81 | 92.81 | key_not_in_map |  |
| leave-application-02.pdf | leave-application | 0 | f2f60bfc-9d73-40c3-a05f-6d2188f3f93a | (Sign and print full name) | (sign and print full name) | Applicant | 80.00 | 80.00 | key_not_in_map |  |
| leave-application-03.pdf | leave-application | 0 | 04f5579e-c6d4-4616-abaf-6d9eedb9e2fe | To: | to | Board of Directors and Human Resources Department | 93.05 | 93.05 | key_not_in_map |  |
| leave-application-03.pdf | leave-application | 0 | 2615e2d4-876f-4f88-b443-217818103cf9 | (Sign and print full name) | (sign and print full name) | Applicant | 46.12 | 46.12 | key_not_in_map |  |
| payment-request-01.pdf | payment-request | 0 | 54b08fe0-f70b-4f97-93e0-675b4ff0f1a3 | Chief Accountant | chief accountant | (Sign and print full name) | 64.48 | 64.48 | key_not_in_map |  |
| payment-request-01.pdf | payment-request | 0 | e9eef454-b3a7-425e-8581-8d59fb2540e2 | Requester | requester | (Sign and print full name) | 99.40 | 99.40 | key_not_in_map |  |
| payment-request-02.jpg | payment-request | 0 | 986b41d7-c15f-4389-b28b-473cd636e596 | Chief Accountant | chief accountant | (Sign and print full name) | 64.76 | 64.76 | key_not_in_map |  |
| payment-request-02.jpg | payment-request | 0 | 57509781-c545-4d9b-9580-f70feab57b7b | Requester | requester |  | 81.19 | 81.19 | key_not_in_map |  |
| payment-request-02.jpg | payment-request | 0 | 1a6e18c7-2781-4f7a-93ec-d50aabdcbce3 | (Sign and print full name) | (sign and print full name) |  | 99.38 | 99.38 | key_not_in_map |  |
| payment-request-03.jpg | payment-request | 0 | 510de0f6-0248-4b63-8e06-2d3a1ccec144 | Chief Accountant | chief accountant | (Sign and print full name) | 64.56 | 64.56 | key_not_in_map |  |
| payment-request-03.jpg | payment-request | 0 | 7a0f589e-15e0-42e3-bd55-da8e95ba7ee4 | Requester | requester |  | 81.21 | 81.21 | key_not_in_map |  |
| payment-request-03.jpg | payment-request | 0 | af365f12-cd04-4608-939c-91bc82a034d0 | (Sign and print full name) | (sign and print full name) |  | 99.43 | 99.43 | key_not_in_map |  |
| sale-contract-01.pdf | sale-contract | 1 | d1d2990b-eca9-4f96-9103-d79f0a032492 | ARTICLE 1. GOODS | article 1. goods | The seller shall deliver 3298 units of goods to the buyer according to the list attached to this agreement. | 90.93 | 90.93 | key_not_in_map |  |
| sale-contract-01.pdf | sale-contract | 2 | a5a33d11-1cf7-4937-b923-ad20f42c8da8 | ARTICLE 3. RESPONSIBILITIES OF THE PARTIES | article 3. responsibilities of the parties | The seller is responsible for the quality of the goods. The buyer shall pay on time as agreed. Defective goods may be exchanged within 7 days of delivery. | 68.89 | 68.89 | key_not_in_map |  |
| sale-contract-01.pdf | sale-contract | 2 | e2b3450d-7b67-424e-b808-e6d8c1aa4da2 | SELLER | seller |  | 87.93 | 87.93 | key_not_in_map |  |
| sale-contract-01.pdf | sale-contract | 2 | 3a2ee70c-4408-4d27-afde-78f870243864 | BUYER | buyer | (Sign and print full name) | 86.41 | 86.41 | key_not_in_map |  |
| sale-contract-01.pdf | sale-contract | 2 | 12c19fa9-b791-4366-af82-62d00a59b3db | (Sign and print full name) | (sign and print full name) |  | 98.12 | 98.12 | key_not_in_map |  |
| sale-contract-02.pdf | sale-contract | 1 | ceebabd2-e157-4021-8d1e-6bceb91860a2 | ARTICLE 1. GOODS | article 1. goods | The seller shall deliver 4672 units of goods to the buyer according to the list attached to this agreement. | 89.39 | 89.39 | key_not_in_map |  |
| sale-contract-02.pdf | sale-contract | 2 | c39826e6-86c7-44fd-b6e2-41da9003b9ba | ARTICLE 3. RESPONSIBILITIES OF THE PARTIES | article 3. responsibilities of the parties | The seller is responsible for the quality of the goods. The buyer shall pay on time as agreed. Defective goods may be exchanged within 7 days of delivery. | 68.56 | 68.56 | key_not_in_map |  |
| sale-contract-02.pdf | sale-contract | 2 | cadfa194-2b8d-4161-907d-bd5ef157bdeb | SELLER | seller | (Sign and print full name) | 87.71 | 87.71 | key_not_in_map |  |
| sale-contract-02.pdf | sale-contract | 2 | cc8780e1-6129-4c6b-9214-f5f079b6fc1e | BUYER | buyer | (Sign and print full name) | 86.71 | 86.71 | key_not_in_map |  |
| sale-contract-03.pdf | sale-contract | 1 | 26a72572-4983-4ff9-ace1-04dc362e8bff | ARTICLE 1. GOODS | article 1. goods | The seller shall deliver 2903 units of goods to the buyer according to the list attached to this agreement. | 88.01 | 88.01 | key_not_in_map |  |
| sale-contract-03.pdf | sale-contract | 2 | 39022a97-8e7d-4cc0-9018-e0f2455b5326 | ARTICLE 3. RESPONSIBILITIES OF THE PARTIES | article 3. responsibilities of the parties | The seller is responsible for the quality of the goods. The buyer shall pay on time as agreed. Defective goods may be exchanged within 7 days of delivery. | 68.15 | 68.15 | key_not_in_map |  |
| sale-contract-03.pdf | sale-contract | 2 | d0967f24-ef6a-4783-ba4e-8d2b0df6121c | SELLER | seller | (Sign and print full name) | 87.71 | 87.71 | key_not_in_map |  |
| sale-contract-03.pdf | sale-contract | 2 | 9a10c1b5-1427-46d2-a455-8c0b0d396b6e | BUYER | buyer | (Sign and print full name) | 86.38 | 86.38 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | 482063a6-b4f2-4880-af11-d0251fae51c3 | SERVICE AGREEMENT NO. | service agreement no. | 01/2026 | 91.16 | 91.16 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | 82335399-a6c7-4107-aa8c-3d97a70eaafb | ARTICLE 1. SCOPE OF SERVICES | article 1. scope of services | Party B shall provide Party A with document digitization and archiving services for an estimated volume of 12,000 pages per month. | 92.98 | 92.98 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | 29c373ab-20b4-46cf-9fb7-2ccd70a04ff0 | ARTICLE 3. COMMITMENTS OF THE PARTIES | article 3. commitments of the parties | Both parties agree to perform all terms set out in this agreement. Any dispute shall first be resolved through negotiation. | 91.39 | 91.39 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | eb31126c-5658-44f8-8020-6b55247ebae3 | REPRESENTATIVE OF PARTY B | representative of party b |  | 46.50 | 46.50 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | 86e48f29-ab7d-40b2-926e-b5ed4ce518f7 | REPRESENTATIVE OF PARTY A | representative of party a |  | 89.66 | 89.66 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | 9a559800-58b6-4598-9053-85d4ce0202ba | (Sign and print full name) | (sign and print full name) |  | 94.36 | 94.36 | key_not_in_map |  |
| service-agreement-01.pdf | service-contract | 0 | 4a6d3f90-9b5b-4eb6-b2e2-0cf649540aed | (Sign and print full name) | (sign and print full name) |  | 91.41 | 91.41 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | 1c8caaf6-3b2b-4691-82af-00dc8afd77a5 | SERVICE AGREEMENT NO. | service agreement no. | 44/2026 | 91.92 | 91.92 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | d7ef0a04-7b20-4143-9cbb-be6d84cc1427 | This agreement is made on | this agreement is made on | 02/10/2026 | 57.10 | 57.10 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | 4f1e53c7-a7f0-45b9-a29f-2887713475b6 | ARTICLE 1. SCOPE OF SERVICES | article 1. scope of services | Party B shall provide Party A with printing services services for an estimated volume of 2,000 units per month. | 90.66 | 90.66 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | 57fdc947-929d-4e74-8c82-4bc95bd2a00c | ARTICLE 3. COMMITMENTS OF THE PARTIES | article 3. commitments of the parties | Both parties agree to perform all terms set out in this agreement. Any dispute shall first be resolved through negotiation. | 71.32 | 71.32 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | 5f3579b2-6371-45c9-a12d-dcf4294a6808 | REPRESENTATIVE OF PARTY B | representative of party b |  | 59.49 | 59.49 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | 69c2cca8-5511-4627-ae1b-b366b584aeec | REPRESENTATIVE OF PARTY A | representative of party a |  | 34.67 | 34.67 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | 0b82a456-465c-4c14-aac8-dfb07ab18700 | (Sign and print full name) | (sign and print full name) |  | 95.86 | 95.86 | key_not_in_map |  |
| service-contract-01.pdf | service-contract | 0 | e4589f67-4057-49a5-a2b0-3347dceda3ab | (Sign and print full name) | (sign and print full name) |  | 96.41 | 96.41 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 789ebe40-5610-47d7-8e1f-0cee21372999 | SERVICE AGREEMENT NO. | service agreement no. | 60/2026 | 91.19 | 91.19 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 91893be2-9a2c-408e-948d-b89aedf0819b | ARTICLE 1. SCOPE OF SERVICES | article 1. scope of services | Party B shall provide Party A with computer maintenance services for an estimated volume of 8,000 units per month. | 93.04 | 93.04 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 7b5672af-e1bb-4b3d-828a-99a91037362e | ARTICLE 3. COMMITMENTS OF THE PARTIES | article 3. commitments of the parties | Both parties agree to perform all terms set out in this agreement. Any dispute shall first be resolved through negotiation. | 91.02 | 91.02 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 811e3d48-b338-4863-bd31-abecff90a402 | REPRESENTATIVE OF PARTY B | representative of party b |  | 46.94 | 46.94 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 0f3b15f1-b212-4717-8300-f1ff729f0a3d | REPRESENTATIVE OF PARTY | representative of party |  | 39.43 | 39.43 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 903a7be8-3c29-4804-9d17-3d9bd466fd27 | (Sign and print full name) | (sign and print full name) |  | 89.97 | 89.97 | key_not_in_map |  |
| service-contract-02.pdf | service-contract | 0 | 30b26a17-392d-4321-93dd-3061ba626d77 | (Sign and print full name) | (sign and print full name) |  | 93.17 | 93.17 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | 208cd606-66ed-4f2e-9668-e7bb1f0fff42 | SERVICE AGREEMENT NO. | service agreement no. | 49/2026 | 91.58 | 91.58 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | 4ffeb7f5-bf98-425e-a62c-b954a1619547 | This agreement is made on | this agreement is made on | 11/19/2026 | 59.49 | 59.49 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | 6579312e-ff5b-40e7-815c-793ed5551c7d | ARTICLE 1. SCOPE OF SERVICES | article 1. scope of services | Party B shall provide Party A with freight transportation services for an estimated volume of 11,000 units per month. | 93.27 | 93.27 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | d873c3fa-a9bd-49b2-9f59-7c817a256d71 | ARTICLE 3. COMMITMENTS OF THE PARTIES | article 3. commitments of the parties | Both parties agree to perform all terms set out in this agreement. Any dispute shall first be resolved through negotiation. | 91.77 | 91.77 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | 7d02cd14-6951-43af-afb1-c18badf3b066 | REPRESENTATIVE OF PARTY B | representative of party b |  | 47.21 | 47.21 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | 7290357d-29a6-480c-b97e-3f8c719d5e51 | REPRESENTATIVE OF PARTY A | representative of party a |  | 45.47 | 45.47 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | 64abe17b-658c-425b-ae6c-3c4bf5c3d6bf | (Sign and print full name) | (sign and print full name) |  | 94.01 | 94.01 | key_not_in_map |  |
| service-contract-03.pdf | service-contract | 0 | d1f0fda0-1b1d-4795-98cf-a64912b459aa | (Sign and print full name) | (sign and print full name) |  | 91.42 | 91.42 | key_not_in_map |  |
| staff-id-replacement-01.jpg | staff-id-replacement | 0 | fa759f1b-3a1c-4c07-ae04-2c5c881ebbe7 | To: | to | Human Resources Department | 93.75 | 93.75 | key_not_in_map |  |
| staff-id-replacement-01.jpg | staff-id-replacement | 0 | bf8e3dda-1684-41b0-8f04-b6514ac53d3d | REASON FOR APPLICATION | reason for application | I lost my staff ID card on December 2, 2026 while traveling between campuses. I respectfully request the University to issue a replacement card. | 93.03 | 93.03 | key_not_in_map |  |
| staff-id-replacement-01.jpg | staff-id-replacement | 0 | 461e3f83-8681-4487-97a0-260f28d24768 | ATTACHED DOCUMENTS | attached documents | 1. Loss report confirmed by the department. 2.A valid 3x4 cm portrait photo. | 64.99 | 64.99 | key_not_in_map |  |
| staff-id-replacement-01.jpg | staff-id-replacement | 0 | 7c7ce0a9-9e95-4419-acdb-21680814ac86 | Applicant (Sign and print full name) | applicant (sign and print full name) |  | 60.43 | 60.43 | key_not_in_map |  |
| staff-id-replacement-02.pdf | staff-id-replacement | 0 | cd31ad38-6e93-4663-a18a-623dfdb6bbcd | To: | to | Human Resources Department | 93.65 | 93.65 | key_not_in_map |  |
| staff-id-replacement-02.pdf | staff-id-replacement | 0 | 1dc4ea47-f7d9-4b18-984a-9c72c4456f88 | REASON FOR APPLICATION | reason for application | I lost my staff ID card on 01/09/2026. I respectfully request the University to issue a replacement card. | 92.94 | 92.94 | key_not_in_map |  |
| staff-id-replacement-02.pdf | staff-id-replacement | 0 | b809ec2a-bee1-4cc0-80bc-08c9c102e1b4 | ATTACHED DOCUMENTS | attached documents | 1. Loss report confirmed by the department. 2. A valid 3x4 cm portrait photo. | 70.53 | 70.53 | key_not_in_map |  |
| staff-id-replacement-02.pdf | staff-id-replacement | 0 | b7cf1958-ee5e-45b5-b211-857ade198c0f | Applicant (Sign and print full name) | applicant (sign and print full name) |  | 94.82 | 94.82 | key_not_in_map |  |
| staff-id-replacement-03.jpg | staff-id-replacement | 0 | 4d6deb77-68ea-48ca-a063-2ce200bdd2a8 | To: | to | Human Resources Department | 94.09 | 94.09 | key_not_in_map |  |
| staff-id-replacement-03.jpg | staff-id-replacement | 0 | 9a44893b-6cc1-4e0e-8ea0-097dfc21c159 | REASON FOR APPLICATION | reason for application | I lost my staff ID card on 01/14/2026. I respectfully request the University to issue a replacement card. | 92.89 | 92.89 | key_not_in_map |  |
| staff-id-replacement-03.jpg | staff-id-replacement | 0 | a02a5382-82d1-447f-a846-01e567c316d9 | ATTACHED DOCUMENTS | attached documents | 1. Loss report confirmed by the department. 2. A valid 3x4 cm portrait photo. | 69.69 | 69.69 | key_not_in_map |  |
| staff-id-replacement-03.jpg | staff-id-replacement | 0 | 9a7a0ff8-1ac5-4c79-a249-e784d648161d | Applicant | applicant |  | 49.15 | 49.15 | key_not_in_map |  |
| staff-id-replacement-03.jpg | staff-id-replacement | 0 | a5f42890-cbb3-4a61-a276-0b9264adca84 | (Sign and print full name) | (sign and print full name) |  | 96.05 | 96.05 | key_not_in_map |  |
| staff-id-replacement-04.pdf | staff-id-replacement | 0 | 53d56819-955d-40af-a268-6fea8143754c | To: | to | Human Resources Department | 93.69 | 93.69 | key_not_in_map |  |
| staff-id-replacement-04.pdf | staff-id-replacement | 0 | e777ca01-15c2-4369-a526-25596afd86fd | REASON FOR APPLICATION | reason for application | I lost my staff ID card on 01/17/2026. I respectfully request the University to issue a replacement card. | 92.55 | 92.55 | key_not_in_map |  |
| staff-id-replacement-04.pdf | staff-id-replacement | 0 | df353cdb-4402-4bcd-b476-7ec1eff411cc | ATTACHED DOCUMENTS | attached documents | 1. Loss report confirmed by the department. 2. A valid 3x4 cm portrait photo. | 70.53 | 70.53 | key_not_in_map |  |
| student-confirmation-01.pdf | student-confirmation | 0 | 20a6662a-5d23-4bc4-935d-71fb39dfd4de | CONFIRMATION | confirmation | The University confirms that the above-named student is enrolled full-time in semester 2 2026-2027 academic year. | 58.75 | 58.75 | key_not_in_map |  |
| student-confirmation-01.pdf | student-confirmation | 0 | 8c49e948-b638-4770-ac4d-1f0cc2ad0f18 | of the | of the |  | 58.63 | 58.63 | key_not_in_map |  |
| student-confirmation-02.jpg | student-confirmation | 0 | fdb1d4b2-4079-4f0d-aedb-6f210157103c | CONFIRMATION | confirmation | The University confirms that the above-named student is enrolled full-time in semester 2 2026-2027 academic year. | 65.17 | 65.17 | key_not_in_map |  |
| student-confirmation-02.jpg | student-confirmation | 0 | 349440b0-ac0f-4e28-a154-78683ac8b04f | of the | of the |  | 56.89 | 56.89 | key_not_in_map |  |
| student-confirmation-03.pdf | student-confirmation | 0 | f01f08d7-9f75-4f82-90cf-334a92a07ece | CONFIRMATION | confirmation | The University confirms that the above-named student is enrolled full-time in semester 2 2026-2027 academic year. | 58.72 | 58.72 | key_not_in_map |  |
| student-confirmation-03.pdf | student-confirmation | 0 | 7b6f3ade-3197-475a-b6ad-0ceb3ec4e97b | of the | of the |  | 54.50 | 54.50 | key_not_in_map |  |
| transfer-request-01.jpg | transfer-request | 0 | ede21552-fa85-4ef6-a426-1d5a1a7c5e70 | To: | to | Board of Directors | 94.31 | 94.31 | key_not_in_map |  |
| transfer-request-01.jpg | transfer-request | 0 | 2e5ef27d-dff4-4fc6-998b-145cb1a516a2 | REASON | reason | Family circumstances require me to work closer to home. I confirm that I will hand over all work and documents before the transfer date. | 64.53 | 64.53 | field_not_in_doc_type | reason |
| transfer-request-01.jpg | transfer-request | 0 | 34658179-f2a3-4f27-835c-5c096a93abe8 | Applicant | applicant |  | 69.14 | 69.14 | key_not_in_map |  |
| transfer-request-01.jpg | transfer-request | 0 | 8f445b4d-af9c-4ab3-b918-e208ed684938 | (Sign and print full name) | (sign and print full name) |  | 80.00 | 80.00 | key_not_in_map |  |
| transfer-request-02.jpg | transfer-request | 0 | 0526e2a3-86b8-416e-a01f-7552d640fe09 | To: | to | Board of Directors | 93.91 | 93.91 | key_not_in_map |  |
| transfer-request-02.jpg | transfer-request | 0 | 18d52eb4-5ca1-4e80-8d3e-89aa403d49ff | REASON | reason | Personal preference aligned with my professional training. I confirm that I will hand over all work and documents before the transfer date. | 59.02 | 59.02 | field_not_in_doc_type | reason |
| transfer-request-02.jpg | transfer-request | 0 | 971efebd-a44f-4be8-b5ea-35766d1d8044 | Applicant | applicant |  | 84.82 | 84.82 | key_not_in_map |  |
| transfer-request-02.jpg | transfer-request | 0 | f31de0c8-7f58-48cb-a994-eedf040583cf | (Sign and print full name) | (sign and print full name) |  | 80.00 | 80.00 | key_not_in_map |  |
| transfer-request-03.jpg | transfer-request | 0 | db1a281f-b865-4642-862f-450c2c2d2355 | To: | to | Board of Directors | 94.17 | 94.17 | key_not_in_map |  |
| transfer-request-03.jpg | transfer-request | 0 | fc61ee1d-dec0-4d39-9d26-f43628309cbc | Applicant | applicant |  | 86.20 | 86.20 | key_not_in_map |  |
| transfer-request-03.jpg | transfer-request | 0 | 4ad782e4-9556-400f-b2c6-2a9c6ebe73d0 | (Sign and print full name) | (sign and print full name) |  | 80.00 | 80.00 | key_not_in_map |  |

Key chuẩn hoá không có trong `benchmark/forms-key-map.csv` ghi lý do key_not_in_map, không bao giờ tính là đúng, không gán đoán theo tên gần giống. Key map tới field không thuộc loại tài liệu ghi lý do field_not_in_doc_type, không tính đúng, không tính sai. Cả hai nhóm không vào tử/mẫu accuracy/coverage.

## extra_pairs

Không có extra_pairs.

## Lỗi cấu trúc KEY/VALUE

### KEY không có VALUE

Không có.

### VALUE không có KEY

Không có.

Hai nhóm này không tính vào đúng/sai/trống và không vào tử/mẫu accuracy/coverage.

## Slot không chấm được (excluded)

Các dòng `scorable = no` trong gt-aligned.csv: không vào tử/mẫu accuracy/coverage, chỉ liệt kê để đối chiếu.

| File | Loại | Alias | Lần xuất hiện | Field | Trang | Ghi chú |
|---|---|---|---|---|---|---|
| lease-agreement-01.pdf | lease-agreement | lessee_address | 2 | address |  | GT chỉ có một dòng address (lessor); mẫu không có dòng địa chỉ lessee nên không có đáp án chuẩn cho lessee_address |

## Confidence

Phạm vi: chỉ slot scorable đã trả lời (nhãn Đúng hoặc Sai) và có confidence khác null; slot Trống không vào mẫu số. FORMS dùng pair_confidence = min(key_confidence, value_confidence) (mục 7.5); Queries dùng confidence của QUERY_RESULT.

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

Ngưỡng 80 lấy từ LOW_CONFIDENCE_THRESHOLD (src/backend/handler.py:30) và docs/architecture/api-contract.md:224. Nhóm rỗng ghi "-", không ghi 0.

Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế.

### Kiểm tra schema confidence FORMS (mục 7.5)

KEY_VALUE_SET: 439 block KEY, 439 block VALUE trong 30 file raw. WORD con của KEY/VALUE: 2735 block, trong đó 2735 block có Confidence. schema_ok: có.

| Nhóm block | Số block | Confidence hợp lệ (0-100) | Thiếu Confidence | Không phải số | Ngoài 0-100 | Min | Max |
|---|---|---|---|---|---|---|---|
| KEY | 439 | 439 | 0 | 0 | 0 | 34.67 | 99.56 |
| VALUE | 439 | 439 | 0 | 0 | 0 | 34.67 | 99.56 |
| WORD con của KEY/VALUE | 2735 | 2735 | 0 | 0 | 0 | 50.04 | 100.00 |

Cả KEY và VALUE đều có Confidence là số trong 0-100: key_confidence = Confidence của block KEY, value_confidence = Confidence của block VALUE, pair_confidence = min(key_confidence, value_confidence). Cả ba cột lưu trong forms-slots.csv; key_confidence và value_confidence lưu trong forms-pairs.csv. WORD có hay không có Confidence không ảnh hưởng bước này.

## Latency

| Feature | Kịch bản | n | Mean (s) | Median (s) | Min (s) | Max (s) | File có số đo | Thời điểm đo (UTC) | Region |
|---|---|---|---|---|---|---|---|---|---|
| QUERIES | Sync, 1 trang (Queries) | 20 | 2.69 | 2.59 | 1.95 | 3.92 | 20/20 | 2026-12-30T11:58:04.765Z .. 2026-12-30T11:59:38.235Z | us-east-1 |
| QUERIES | Async, nhiều trang (Queries) | 10 | 7.97 | 5.57 | 4.84 | 22.31 | 10/10 | 2026-12-30T11:56:45.006Z .. 2026-12-30T11:58:43.337Z | us-east-1 |
| FORMS | Sync, 1 trang (FORMS) | 20 | 2.77 | 2.86 | 2.05 | 3.68 | 20/20 | 2026-12-31T07:07:30.752Z .. 2026-12-31T07:09:06.897Z | us-east-1 |
| FORMS | Async, nhiều trang (FORMS) | 10 | 5.81 | 5.46 | 4.62 | 8.86 | 10/10 | 2026-12-31T07:06:35.631Z .. 2026-12-31T07:08:12.678Z | us-east-1 |

Thời gian đo bằng time.perf_counter() chỉ quanh lời gọi API: sync từ trước AnalyzeDocument tới khi nhận đủ response với FeatureTypes = ["FORMS"], không gửi QueriesConfig; async từ trước StartDocumentAnalysis tới khi JobStatus = SUCCEEDED và lấy đủ mọi trang NextToken của GetDocumentAnalysis. Không tính đọc file, upload S3, tạo SDK client. Poll async: gọi ngay lần đầu sau khi start, sau đó sleep cố định 1 giây giữa các lần gọi, nên độ phân giải latency async khoảng 1 giây cộng thời gian gọi API cuối. Mỗi file gọi đúng một lần, không retry; file lỗi đếm riêng và không vào bảng này. Probe (nếu có) không tính.

Ghi chú so sánh latency: Queries đo ở Task 2 (2026-12-30T11:58:04.765Z .. 2026-12-30T11:59:38.235Z sync, 2026-12-30T11:56:45.006Z .. 2026-12-30T11:58:43.337Z async), FORMS đo ở Task 3 (2026-12-31T07:07:30.752Z .. 2026-12-31T07:09:06.897Z sync, 2026-12-31T07:06:35.631Z .. 2026-12-31T07:08:12.678Z async); cùng 30 file, cùng máy, cùng vùng ghi trong bảng. Hai feature đo riêng nên khi so sánh trực tiếp phải đọc kèm hai mốc thời điểm đo này (mục 9.1).

Ghi chú định tuyến: backend hiện định tuyến mọi PDF sang async (MODE_BY_TYPE, src/backend/handler.py:38). Benchmark chia theo số trang, PDF 1 trang gọi sync; dòng "Sync, 1 trang" của PDF trong bảng là số liệu của benchmark, không phải đường đi hiện tại của ứng dụng với PDF. Ảnh JPG/PNG 1 trang gọi sync ở cả hai.

### Chi tiết async FORMS

| File | JobId | JobStatus | Số lần poll | Thời gian poll (s) | Trang NextToken | Số lời gọi API | Latency (s) |
|---|---|---|---|---|---|---|---|
| employment-contract-01.pdf | 6b53d8f64a7f7165ee9d22b06ebe0a0dd0336e896fb00b8be480b81195348d3d | SUCCEEDED | 6 | 2.55 | 0 | 7 | 8.86 |
| employment-contract-02.pdf | 157fdd78aa33915b2a8e561f10a43f863b01196c5fbcb02934718f0f81119e71 | SUCCEEDED | 4 | 2.77 | 0 | 5 | 6.17 |
| employment-contract-03.pdf | ec4a4baa9d0ea4c46f1e094d7f781cb7614d7350b91cffc0b3326857125c1375 | SUCCEEDED | 4 | 2.01 | 0 | 5 | 5.44 |
| lease-agreement-01.pdf | 4d4e10a61fd6ccd7240ef1875ed470cf25b410c3bf9d4582f08acd732e9d245b | SUCCEEDED | 4 | 2.84 | 0 | 5 | 6.23 |
| lease-agreement-02.pdf | 36700360abdeb79f91978fee43a8fe24aed082a384fb804403ff0c7d343a0e39 | SUCCEEDED | 4 | 2.04 | 0 | 5 | 5.48 |
| lease-agreement-03.pdf | 5e24a32522c7362000d7071a3493dc227ed1569940041c763b1cbb56ed2d8cce | SUCCEEDED | 3 | 2.22 | 0 | 4 | 4.62 |
| lease-agreement-04.pdf | 444f745190aa5d986fd4d86c04467b34fa193120d17f6276f961a3ecb08eeb11 | SUCCEEDED | 4 | 2.19 | 0 | 5 | 5.62 |
| sale-contract-01.pdf | bfebdef5ad30badc67886d50cdfaa4728618059044b65c35338a1f9a88640dcf | SUCCEEDED | 4 | 1.89 | 0 | 5 | 5.36 |
| sale-contract-02.pdf | a62f4031fb93a61a26c89cf4d50cfb5c5ff81082d5244645cc8459a99ba315cc | SUCCEEDED | 3 | 2.48 | 0 | 4 | 4.89 |
| sale-contract-03.pdf | 263f2858bcfd03edbadc12d77d034c7835e96339bdb660c36d35465a3e748b39 | SUCCEEDED | 4 | 2.01 | 0 | 5 | 5.43 |

### File lỗi trong lượt đo

Không có file nào lỗi trong lượt đo (forms-timing.csv không có dòng status khác ok).

## Kiểm tra 5 cặp đầu mỗi file

Kiểm 150 cặp đầu (tối đa 5 cặp mỗi file, theo thứ tự đọc) với nhãn trong forms-key-map.csv: 134 cặp khớp, 16 cặp lệch.

| File | Vị trí | Block | Trang | Key raw | Key chuẩn hoá | Field khớp | Kết quả |
|---|---|---|---|---|---|---|---|
| employment-contract-01.pdf | 1 | 032fa3e6-7e7b-4f24-a0e1-223af32b931d | 1 | Contract number: | contract number | contract_number | ok |
| employment-contract-01.pdf | 2 | aaeccf13-789f-468c-aab9-28a23b6dff9b | 1 | Signing date: | signing date | signing_date | ok |
| employment-contract-01.pdf | 3 | c9dbb2e7-0568-43db-85bc-eb446cd9aad2 | 1 | Company name: | company name | company_name | ok |
| employment-contract-01.pdf | 4 | c59774c0-4a7a-4bdd-8c2a-61a5413e88a2 | 1 | Tax ID: | tax id | tax_id | ok |
| employment-contract-01.pdf | 5 | d3410e71-b898-44b0-945c-45edbb0ca8fa | 1 | Address: | address | address | ok |
| employment-contract-02.pdf | 1 | 1193a4ad-a915-496d-8242-8581881fcf16 | 1 | Contract number: | contract number | contract_number | ok |
| employment-contract-02.pdf | 2 | c090415f-147e-4f81-a89a-2146ff631b18 | 1 | Signing date: | signing date | signing_date | ok |
| employment-contract-02.pdf | 3 | 4b88f152-7b9d-4835-84d8-79277920c0d5 | 1 | Company name: | company name | company_name | ok |
| employment-contract-02.pdf | 4 | b4d84dad-77a5-4525-bf14-8400e34e530b | 1 | Tax ID: | tax id | tax_id | ok |
| employment-contract-02.pdf | 5 | 34608069-bcdb-44a7-a5a0-fefc676d18dd | 1 | Address: | address | address | ok |
| employment-contract-03.pdf | 1 | 6efba914-0d60-4f3f-b934-88f526f471fb | 1 | Contract number: | contract number | contract_number | ok |
| employment-contract-03.pdf | 2 | 5ec3f487-dfd9-41a8-9b8a-17d7c2042477 | 1 | Signing date: | signing date | signing_date | ok |
| employment-contract-03.pdf | 3 | e82aeeeb-ced5-40e2-8da8-3b04872cc2f9 | 1 | Company name: | company name | company_name | ok |
| employment-contract-03.pdf | 4 | 7438922e-f8ce-4c1b-b004-b1251347768b | 1 | Tax ID: | tax id | tax_id | ok |
| employment-contract-03.pdf | 5 | b8577da6-b906-476c-b26e-99a768dceb96 | 1 | Address: | address | address | ok |
| lease-agreement-01.pdf | 1 | a6eb8f55-e3fb-407e-bea4-10aa907ed578 | 1 | Contract number: | contract number | contract_number | ok |
| lease-agreement-01.pdf | 2 | 50027e81-0837-41bf-86aa-0daebe4bf1b0 | 1 | Signing date: | signing date | signing_date | ok |
| lease-agreement-01.pdf | 3 | 1dac1630-76ed-4ecd-86e5-8f8dac8219d2 | 1 | Full name: | full name | full_name | ok |
| lease-agreement-01.pdf | 4 | ad79cb9d-5f46-4548-963b-7f0d9f0c16dd | 1 | ID number: | id number | id_number | ok |
| lease-agreement-01.pdf | 5 | e4a24c31-3253-4e36-875b-5ded7f7643de | 1 | Address: | address | address | ok |
| lease-agreement-02.pdf | 1 | dae01356-a7cb-4388-8d67-326ee522c174 | 1 | Contract number: | contract number | contract_number | ok |
| lease-agreement-02.pdf | 2 | 2ca8ff47-de89-4886-b74f-794777804f30 | 1 | Signing date: | signing date | signing_date | ok |
| lease-agreement-02.pdf | 3 | ae805398-d065-4af6-98f8-a31acac3df5c | 1 | Full name: | full name | full_name | ok |
| lease-agreement-02.pdf | 4 | 8c19d1fc-99ce-44ee-a75f-4ea3a9792300 | 1 | ID number: | id number | id_number | ok |
| lease-agreement-02.pdf | 5 | 43653dd1-1b8b-483f-b4fc-c2dd649e2cc6 | 1 | Address: | address | address | ok |
| lease-agreement-03.pdf | 1 | aefb3008-fc48-46dc-ab95-2b46425484b3 | 1 | Contract number: | contract number | contract_number | ok |
| lease-agreement-03.pdf | 2 | c3e9503f-79a4-40ce-9281-38d9399ef11a | 1 | Signing date: | signing date | signing_date | ok |
| lease-agreement-03.pdf | 3 | 662d2f78-6f9c-46d4-94fa-7c59d758e111 | 1 | Full name: | full name | full_name | ok |
| lease-agreement-03.pdf | 4 | 13601f74-97fc-4fef-8ad0-57bff2a5495f | 1 | ID number: | id number | id_number | ok |
| lease-agreement-03.pdf | 5 | 62b0d25f-c4d8-4601-8251-77604e6b6711 | 1 | Address: | address | address | ok |
| lease-agreement-04.pdf | 1 | f169a076-906f-4c0e-9664-be27e51690dd | 1 | Contract number: | contract number | contract_number | ok |
| lease-agreement-04.pdf | 2 | 8d812b80-e792-45ec-ba79-1eb2c8597724 | 1 | Signing date: | signing date | signing_date | ok |
| lease-agreement-04.pdf | 3 | fb7291ed-8a52-4e09-828e-e7f266fdcc5b | 1 | Full name: | full name | full_name | ok |
| lease-agreement-04.pdf | 4 | 82f7e820-0afe-40e5-bbbb-134d1ae98d83 | 1 | ID number: | id number | id_number | ok |
| lease-agreement-04.pdf | 5 | 97a52fef-d2eb-4050-ad5b-3bbd50d8d681 | 1 | Address: | address | address | ok |
| leave-application-01.jpg | 1 | d5af5b55-b03e-4fbf-9560-1d11011eb775 | 0 | To: | to |  | mismatch |
| leave-application-01.jpg | 2 | 72db7f8f-51a0-4a33-947d-97a0cff0dc88 | 0 | Full name: | full name | full_name | ok |
| leave-application-01.jpg | 3 | bacdc508-7a95-49bd-a5ac-5fe11b9a4002 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| leave-application-01.jpg | 4 | 9f4b28ed-dd11-4c80-9747-54433330cebf | 0 | Department: | department | department | ok |
| leave-application-01.jpg | 5 | 84ffba7f-2295-41f7-8005-4f281b180aa5 | 0 | Position: | position | position | ok |
| leave-application-02.pdf | 1 | 362daca5-576e-4908-9fa1-529072a03748 | 0 | To: | to |  | mismatch |
| leave-application-02.pdf | 2 | d0d549ce-8e72-4a7f-8de2-3e1db0a5be99 | 0 | Full name: | full name | full_name | ok |
| leave-application-02.pdf | 3 | 4d684049-edf9-4226-8caa-2a7c76baeaee | 0 | Date of birth: | date of birth | date_of_birth | ok |
| leave-application-02.pdf | 4 | c83a5225-83e1-4bae-9d81-c6ddaf2bdc73 | 0 | Department: | department | department | ok |
| leave-application-02.pdf | 5 | 3caae9c8-69cc-4c19-96ed-dc717513877e | 0 | Position: | position | position | ok |
| leave-application-03.pdf | 1 | 04f5579e-c6d4-4616-abaf-6d9eedb9e2fe | 0 | To: | to |  | mismatch |
| leave-application-03.pdf | 2 | e12313ff-207a-494b-98e6-b1307f97b0c9 | 0 | Full name: | full name | full_name | ok |
| leave-application-03.pdf | 3 | 0be0518e-1aec-40e1-ae53-2544feec2c32 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| leave-application-03.pdf | 4 | fa418990-6db4-430d-b9cc-1724adc5ac18 | 0 | Department: | department | department | ok |
| leave-application-03.pdf | 5 | 21dd0300-fa46-43ac-87a7-222b6d0d67ed | 0 | Position: | position | position | ok |
| payment-request-01.pdf | 1 | 5c34e3b6-48df-4747-b207-b51d8abe536e | 0 | Voucher number: | voucher number | voucher_number | ok |
| payment-request-01.pdf | 2 | 58e0871b-e7e9-47f4-b6e9-78ee062d5849 | 0 | Date prepared: | date prepared | date_prepared | ok |
| payment-request-01.pdf | 3 | 0841ba3d-2f83-40bc-b7d8-68f335e1b9b3 | 0 | Full name: | full name | full_name | ok |
| payment-request-01.pdf | 4 | 8298ed70-50b8-43d3-be03-c70f373c1ba4 | 0 | Department: | department | department | ok |
| payment-request-01.pdf | 5 | a4eeec46-be4c-4e2d-9e4c-0d20cfffd727 | 0 | Account number: | account number | account_number | ok |
| payment-request-02.jpg | 1 | e6c7857b-b286-4b87-ba33-7317dc6a5b37 | 0 | Voucher number: | voucher number | voucher_number | ok |
| payment-request-02.jpg | 2 | 84ad0351-b468-4c13-9410-3dc6145000db | 0 | Date prepared: | date prepared | date_prepared | ok |
| payment-request-02.jpg | 3 | 51d3fb14-6711-42df-8a69-7a1390a2cbb9 | 0 | Full name: | full name | full_name | ok |
| payment-request-02.jpg | 4 | 32159562-a0b7-4ab2-b5cf-5ad48149b7b3 | 0 | Department: | department | department | ok |
| payment-request-02.jpg | 5 | 99f4364c-5b95-47a5-84c9-4a05a22725d2 | 0 | Account number: | account number | account_number | ok |
| payment-request-03.jpg | 1 | 56960e9d-b5e3-404a-a0db-a963e4a014fa | 0 | Voucher number: | voucher number | voucher_number | ok |
| payment-request-03.jpg | 2 | 9decfd0e-ca01-4aa2-910b-e8524cf1d0c9 | 0 | Date prepared: | date prepared | date_prepared | ok |
| payment-request-03.jpg | 3 | c318fab3-46ed-41a1-bb82-f993d2a26bbc | 0 | Full name: | full name | full_name | ok |
| payment-request-03.jpg | 4 | 7c94ebac-6726-48aa-a096-a25b3ec12775 | 0 | Department: | department | department | ok |
| payment-request-03.jpg | 5 | feaddc7e-58f5-4a0f-8d9a-81862f46479b | 0 | Account number: | account number | account_number | ok |
| sale-contract-01.pdf | 1 | 6ef5edef-7e65-418d-a9ce-b2a9474ede61 | 1 | Contract number: | contract number | contract_number | ok |
| sale-contract-01.pdf | 2 | ef24d7ca-c3fc-4589-b2da-31107c37358b | 1 | Signing date: | signing date | signing_date | ok |
| sale-contract-01.pdf | 3 | cb1b8211-3370-406f-9b64-df42d9288226 | 1 | Company name: | company name | company_name | ok |
| sale-contract-01.pdf | 4 | b2f2bd90-3545-46d3-978f-131975c89d49 | 1 | Tax ID: | tax id | tax_id | ok |
| sale-contract-01.pdf | 5 | dd4e2173-f564-462e-a398-9bc0cfddae33 | 1 | Address: | address | address | ok |
| sale-contract-02.pdf | 1 | 947c19a1-b0ad-4572-95d8-ef6e9d571302 | 1 | Contract number: | contract number | contract_number | ok |
| sale-contract-02.pdf | 2 | 67de8068-564f-43bd-b5f6-26b2059a5bf3 | 1 | Signing date: | signing date | signing_date | ok |
| sale-contract-02.pdf | 3 | 86634496-0603-4c44-bbad-f87072daccd6 | 1 | Company name: | company name | company_name | ok |
| sale-contract-02.pdf | 4 | cb6828d9-8290-49ff-8d7a-d4173f27999a | 1 | Tax ID: | tax id | tax_id | ok |
| sale-contract-02.pdf | 5 | 49897c97-a79b-443f-ac8e-e91749899af6 | 1 | Address: | address | address | ok |
| sale-contract-03.pdf | 1 | 7e971ef7-22d0-47ca-b9b1-6c7f0a1f1437 | 1 | Contract number: | contract number | contract_number | ok |
| sale-contract-03.pdf | 2 | 3e583cb8-a0a5-4837-835c-c07392d804c0 | 1 | Signing date: | signing date | signing_date | ok |
| sale-contract-03.pdf | 3 | bce06c98-4f86-4759-996c-1bdeef45dbee | 1 | Company name: | company name | company_name | ok |
| sale-contract-03.pdf | 4 | cfa67527-1d3b-4ed4-ba09-70b0e0de264d | 1 | Tax ID: | tax id | tax_id | ok |
| sale-contract-03.pdf | 5 | b7cad30d-9cc2-4728-ad94-cefff0113655 | 1 | Address: | address | address | ok |
| service-agreement-01.pdf | 1 | 482063a6-b4f2-4880-af11-d0251fae51c3 | 0 | SERVICE AGREEMENT NO. | service agreement no. |  | mismatch |
| service-agreement-01.pdf | 2 | 421defce-69b6-47cc-8748-c0fed2f96b8f | 0 | Company name: | company name | company_name | ok |
| service-agreement-01.pdf | 3 | a633c377-6b0b-4687-87e6-0bee0068d3df | 0 | Tax ID: | tax id | tax_id | ok |
| service-agreement-01.pdf | 4 | 1cb84dfb-aab3-4314-ae83-e6e1b1f24a62 | 0 | Address: | address | address | ok |
| service-agreement-01.pdf | 5 | 27e3eb9e-9a7a-40e0-8506-9430869891a5 | 0 | Authorized representative: | authorized representative | authorized_representative | ok |
| service-contract-01.pdf | 1 | 1c8caaf6-3b2b-4691-82af-00dc8afd77a5 | 0 | SERVICE AGREEMENT NO. | service agreement no. |  | mismatch |
| service-contract-01.pdf | 2 | d7ef0a04-7b20-4143-9cbb-be6d84cc1427 | 0 | This agreement is made on | this agreement is made on |  | mismatch |
| service-contract-01.pdf | 3 | 9d3a0929-e1ac-4161-850f-5911575ee63d | 0 | Company name: | company name | company_name | ok |
| service-contract-01.pdf | 4 | 83191a9e-d680-43af-ab0a-c5649e7c5e21 | 0 | Tax ID: | tax id | tax_id | ok |
| service-contract-01.pdf | 5 | bb293dfc-5b43-48cf-bd12-186369800699 | 0 | Address: | address | address | ok |
| service-contract-02.pdf | 1 | 789ebe40-5610-47d7-8e1f-0cee21372999 | 0 | SERVICE AGREEMENT NO. | service agreement no. |  | mismatch |
| service-contract-02.pdf | 2 | 7009b169-a5b0-4390-a23d-2a3a6084c6f0 | 0 | Company name: | company name | company_name | ok |
| service-contract-02.pdf | 3 | 957b4729-1471-4066-b117-367f22c73c76 | 0 | Tax ID: | tax id | tax_id | ok |
| service-contract-02.pdf | 4 | 703cefc4-3a7c-4d4c-b440-9ce9f94c07a8 | 0 | Address: | address | address | ok |
| service-contract-02.pdf | 5 | aa27623c-0d18-42c5-b1b1-158be9242d41 | 0 | Authorized representative: | authorized representative | authorized_representative | ok |
| service-contract-03.pdf | 1 | 208cd606-66ed-4f2e-9668-e7bb1f0fff42 | 0 | SERVICE AGREEMENT NO. | service agreement no. |  | mismatch |
| service-contract-03.pdf | 2 | 4ffeb7f5-bf98-425e-a62c-b954a1619547 | 0 | This agreement is made on | this agreement is made on |  | mismatch |
| service-contract-03.pdf | 3 | 672d05e3-9eaf-4dd6-89af-35c6279666b4 | 0 | Company name: | company name | company_name | ok |
| service-contract-03.pdf | 4 | 238fb621-1cad-4375-98fb-256481b260e8 | 0 | Tax ID: | tax id | tax_id | ok |
| service-contract-03.pdf | 5 | caab3d7d-2350-47cd-b609-bbf8d0f8ed16 | 0 | Address: | address | address | ok |
| staff-id-replacement-01.jpg | 1 | fa759f1b-3a1c-4c07-ae04-2c5c881ebbe7 | 0 | To: | to |  | mismatch |
| staff-id-replacement-01.jpg | 2 | 8bb9c97c-6d91-4c1a-b13a-08a181db0a99 | 0 | Full name: | full name | full_name | ok |
| staff-id-replacement-01.jpg | 3 | 6d5aa52d-b467-4dff-a28c-159bab1d09ad | 0 | Date of birth: | date of birth | date_of_birth | ok |
| staff-id-replacement-01.jpg | 4 | bb93524a-9858-4f1f-a4a1-823acf6386f6 | 0 | ID number: | id number | id_number | ok |
| staff-id-replacement-01.jpg | 5 | e298dc83-1cd0-43db-8e75-691f9c0b4319 | 0 | Department: | department | department | ok |
| staff-id-replacement-02.pdf | 1 | cd31ad38-6e93-4663-a18a-623dfdb6bbcd | 0 | To: | to |  | mismatch |
| staff-id-replacement-02.pdf | 2 | fe8fb209-f361-4fd4-8e05-07ad1a870fa6 | 0 | Full name: | full name | full_name | ok |
| staff-id-replacement-02.pdf | 3 | 9193a80f-e616-4a6e-8898-b2c1e4ea533a | 0 | Date of birth: | date of birth | date_of_birth | ok |
| staff-id-replacement-02.pdf | 4 | 0fe9f081-cd4c-42e1-99cf-012586297de2 | 0 | ID number: | id number | id_number | ok |
| staff-id-replacement-02.pdf | 5 | 0b17922b-13a7-42dc-ad50-5efb4622ffb7 | 0 | Department: | department | department | ok |
| staff-id-replacement-03.jpg | 1 | 4d6deb77-68ea-48ca-a063-2ce200bdd2a8 | 0 | To: | to |  | mismatch |
| staff-id-replacement-03.jpg | 2 | c46add3a-7f3f-4de6-a218-45746b228069 | 0 | Full name: | full name | full_name | ok |
| staff-id-replacement-03.jpg | 3 | 4c8e9c5c-9a0b-4c38-ab78-b234937685d8 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| staff-id-replacement-03.jpg | 4 | 1fbf2441-7213-411d-bfd8-cdd13720cc31 | 0 | ID number: | id number | id_number | ok |
| staff-id-replacement-03.jpg | 5 | a1ff5675-ae93-4e22-b8b1-b36a87b06a3c | 0 | Department: | department | department | ok |
| staff-id-replacement-04.pdf | 1 | 53d56819-955d-40af-a268-6fea8143754c | 0 | To: | to |  | mismatch |
| staff-id-replacement-04.pdf | 2 | 9c571438-fc90-401c-9ddf-fd73ddd97876 | 0 | Full name: | full name | full_name | ok |
| staff-id-replacement-04.pdf | 3 | 73259991-5fea-4477-a15e-a2ea81e617a8 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| staff-id-replacement-04.pdf | 4 | 4294bbaa-813a-4f4f-b632-d97e941e3f2a | 0 | ID number: | id number | id_number | ok |
| staff-id-replacement-04.pdf | 5 | 10654d84-2046-42e7-b46c-f240ce18920a | 0 | Department: | department | department | ok |
| student-confirmation-01.pdf | 1 | d0cfbcda-5e90-4bfd-bf95-083e81e377f4 | 0 | Full name: | full name | full_name | ok |
| student-confirmation-01.pdf | 2 | 1aec784f-5368-489b-9133-645b25a529a3 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| student-confirmation-01.pdf | 3 | 0988cf26-eef3-4f39-b75f-32d83fac3224 | 0 | Student ID: | student id | student_id | ok |
| student-confirmation-01.pdf | 4 | 4f011322-ff91-46bd-80bd-8a00f54ea120 | 0 | Class: | class | class | ok |
| student-confirmation-01.pdf | 5 | 554a7003-4daa-4745-a646-a9f038aac34a | 0 | Faculty: | faculty | faculty | ok |
| student-confirmation-02.jpg | 1 | 938fe94d-97d8-4a0b-a291-4ea66e06ee50 | 0 | Full name: | full name | full_name | ok |
| student-confirmation-02.jpg | 2 | e9abaed6-f964-4359-bde2-7b88865cf9db | 0 | Date of birth: | date of birth | date_of_birth | ok |
| student-confirmation-02.jpg | 3 | e32b5795-ebfd-4439-a6a0-e4e558e8bcfa | 0 | Student ID: | student id | student_id | ok |
| student-confirmation-02.jpg | 4 | 91fc932a-6cf1-4f5d-99f0-d14c959744bd | 0 | Class: | class | class | ok |
| student-confirmation-02.jpg | 5 | d9b556d8-b1ab-4083-9347-73aa39652f44 | 0 | Faculty: | faculty | faculty | ok |
| student-confirmation-03.pdf | 1 | 23d4cd54-6df2-40f7-9432-a6d795e7c7cf | 0 | Full name: | full name | full_name | ok |
| student-confirmation-03.pdf | 2 | 659d0712-7cb5-4dd4-b5b1-cae2f7f2cb6b | 0 | Date of birth: | date of birth | date_of_birth | ok |
| student-confirmation-03.pdf | 3 | 39d289f8-2113-4d18-a278-fc44f2b77be5 | 0 | Student ID: | student id | student_id | ok |
| student-confirmation-03.pdf | 4 | 297400a5-7a73-4e07-83b0-04f42ee051eb | 0 | Class: | class | class | ok |
| student-confirmation-03.pdf | 5 | 443cf4ba-0719-42a5-a460-3490811deb41 | 0 | Faculty: | faculty | faculty | ok |
| transfer-request-01.jpg | 1 | ede21552-fa85-4ef6-a426-1d5a1a7c5e70 | 0 | To: | to |  | mismatch |
| transfer-request-01.jpg | 2 | f7825bed-785d-46f4-ba28-157234aabca3 | 0 | Full name: | full name | full_name | ok |
| transfer-request-01.jpg | 3 | e1b1ef41-26ac-45a7-bfd6-5beb56fe043d | 0 | Date of birth: | date of birth | date_of_birth | ok |
| transfer-request-01.jpg | 4 | f31c09a4-acff-47d0-b43d-81330510103c | 0 | ID number: | id number | id_number | ok |
| transfer-request-01.jpg | 5 | 6fabdd0c-279b-45c7-8263-7366a5416fa7 | 0 | Current department: | current department | current_department | ok |
| transfer-request-02.jpg | 1 | 0526e2a3-86b8-416e-a01f-7552d640fe09 | 0 | To: | to |  | mismatch |
| transfer-request-02.jpg | 2 | 0227f748-1659-4589-b505-89a7591359e7 | 0 | Full name: | full name | full_name | ok |
| transfer-request-02.jpg | 3 | 958ed0c6-072b-46a5-9ee2-7ee5e15b7252 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| transfer-request-02.jpg | 4 | eb0777a7-5520-43e9-8b9b-053165b48aa1 | 0 | ID number: | id number | id_number | ok |
| transfer-request-02.jpg | 5 | f6f374af-03b0-499b-801e-e3418d265b5a | 0 | Current department: | current department | current_department | ok |
| transfer-request-03.jpg | 1 | db1a281f-b865-4642-862f-450c2c2d2355 | 0 | To: | to |  | mismatch |
| transfer-request-03.jpg | 2 | fc6feae0-fa8b-4dae-904d-167037f5d61c | 0 | Full name: | full name | full_name | ok |
| transfer-request-03.jpg | 3 | 05ae91c7-bc7a-49a2-a88c-d0cd8a0b9ce5 | 0 | Date of birth: | date of birth | date_of_birth | ok |
| transfer-request-03.jpg | 4 | def21c62-dd84-429d-8984-db72f9c822a4 | 0 | ID number: | id number | id_number | ok |
| transfer-request-03.jpg | 5 | b5bc4ddb-855b-4d9f-90a2-8197dd72d173 | 0 | Current department: | current department | current_department | ok |

Có cặp lệch; đã chạy với --ack-first5-warnings nên các cặp lệch ghi lại ở parse_warnings.

## parse_warnings

| File | Loại | Block | Chi tiết |
|---|---|---|---|
| leave-application-01.jpg | first5_key_mismatch | d5af5b55-b03e-4fbf-9560-1d11011eb775 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| leave-application-02.pdf | first5_key_mismatch | 362daca5-576e-4908-9fa1-529072a03748 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| leave-application-03.pdf | first5_key_mismatch | 04f5579e-c6d4-4616-abaf-6d9eedb9e2fe | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| service-agreement-01.pdf | first5_key_mismatch | 482063a6-b4f2-4880-af11-d0251fae51c3 | Cặp 1: key 'SERVICE AGREEMENT NO.' (chuẩn hoá 'service agreement no.') không khớp nhãn trong forms-key-map.csv. |
| service-contract-01.pdf | first5_key_mismatch | 1c8caaf6-3b2b-4691-82af-00dc8afd77a5 | Cặp 1: key 'SERVICE AGREEMENT NO.' (chuẩn hoá 'service agreement no.') không khớp nhãn trong forms-key-map.csv. |
| service-contract-01.pdf | first5_key_mismatch | d7ef0a04-7b20-4143-9cbb-be6d84cc1427 | Cặp 2: key 'This agreement is made on' (chuẩn hoá 'this agreement is made on') không khớp nhãn trong forms-key-map.csv. |
| service-contract-02.pdf | first5_key_mismatch | 789ebe40-5610-47d7-8e1f-0cee21372999 | Cặp 1: key 'SERVICE AGREEMENT NO.' (chuẩn hoá 'service agreement no.') không khớp nhãn trong forms-key-map.csv. |
| service-contract-03.pdf | first5_key_mismatch | 208cd606-66ed-4f2e-9668-e7bb1f0fff42 | Cặp 1: key 'SERVICE AGREEMENT NO.' (chuẩn hoá 'service agreement no.') không khớp nhãn trong forms-key-map.csv. |
| service-contract-03.pdf | first5_key_mismatch | 4ffeb7f5-bf98-425e-a62c-b954a1619547 | Cặp 2: key 'This agreement is made on' (chuẩn hoá 'this agreement is made on') không khớp nhãn trong forms-key-map.csv. |
| staff-id-replacement-01.jpg | first5_key_mismatch | fa759f1b-3a1c-4c07-ae04-2c5c881ebbe7 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| staff-id-replacement-02.pdf | first5_key_mismatch | cd31ad38-6e93-4663-a18a-623dfdb6bbcd | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| staff-id-replacement-03.jpg | first5_key_mismatch | 4d6deb77-68ea-48ca-a063-2ce200bdd2a8 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| staff-id-replacement-04.pdf | first5_key_mismatch | 53d56819-955d-40af-a268-6fea8143754c | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| transfer-request-01.jpg | first5_key_mismatch | ede21552-fa85-4ef6-a426-1d5a1a7c5e70 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| transfer-request-02.jpg | first5_key_mismatch | 0526e2a3-86b8-416e-a01f-7552d640fe09 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |
| transfer-request-03.jpg | first5_key_mismatch | db1a281f-b865-4642-862f-450c2c2d2355 | Cặp 1: key 'To:' (chuẩn hoá 'to') không khớp nhãn trong forms-key-map.csv. |

## Giới hạn

- 30 mẫu tổng hợp tiếng Anh, một region, một tài khoản; đo qua SDK gọi trực tiếp Textract, không qua API Gateway/Lambda; latency phụ thuộc mạng client; async poll cố định 1 giây; PDF 1 trang gọi sync khác định tuyến backend.
- Kịch bản lỗi và tải thử nhỏ thuộc Task 2 (Queries), không lặp lại cho FORMS và không gộp vào số liệu FORMS.
- FORMS chỉ trả các cặp KEY-VALUE Textract nhận ra; key ngoài forms-key-map.csv không được tính đúng và không gán đoán theo tên gần giống (mục 7.2); cặp pair_source = order cần rà tay (mục 7.3).
- Confidence FORMS là pair_confidence = min(key_confidence, value_confidence) theo mục 7.5, không phải xác suất đúng.

