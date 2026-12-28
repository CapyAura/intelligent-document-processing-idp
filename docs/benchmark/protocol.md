# Protocol benchmark: AnalyzeDocument Queries so với FORMS

## 1. Research question

Trên bộ 30 tài liệu mẫu tiếng Anh thuộc 9 loại giấy tờ, hai tính năng AnalyzeDocument Queries và AnalyzeDocument FORMS của AWS Textract khác nhau thế nào về coverage, độ chính xác, confidence và latency khi đối chiếu với ground truth? Confidence của Queries có đủ tin cậy để cảnh báo câu trả lời sai không?

Câu hỏi con:

- Queries: coverage và độ đúng trên 319 slot chấm được, theo loại tài liệu, định dạng file và trang.
- FORMS: coverage và độ đúng trên cùng 319 slot, cộng thêm phần key không map được, key thiếu và giá trị dư.
- Confidence: phân bố confidence của câu trả lời đúng so với câu trả lời sai, tỷ lệ câu trả lời sai có confidence từ ngưỡng 80 trở lên (sai bị bỏ sót khi lọc theo ngưỡng), và tỷ lệ câu trả lời đúng có confidence dưới 80.
- Latency và lỗi: thời gian từ lúc gửi yêu cầu đến lúc có kết quả cho từng file, chạy tuần tự so với tải thử nhỏ 5 yêu cầu đồng thời.

Toàn bộ kết quả trình bày dạng mô tả. Nghiên cứu không kiểm định giả thuyết, không suy rộng ra ngoài 30 file.

## 2. Mẫu và mẫu số

- Mẫu: toàn bộ 30 file trong `samples/`, gồm 21 PDF và 9 JPG, chia 9 loại tài liệu. Không loại file nào.
- `config/query-config.json` có 96 query thuộc 72 alias khác nhau, phủ 50 field của ground truth.
- Một slot là một cặp (file, alias). Số slot mỗi file bằng số query trong config của loại tài liệu đó. Tổng cộng 320 slot cấu hình.
- 1 slot không chấm được, 319 slot chấm được. Mọi báo cáo đều in dòng "320 slot cấu hình, 1 excluded, 319 chấm được".

Slot không chấm được tách thành bảng riêng, không tính vào đúng, sai hay trống:

| File | Alias | Field | Lần | Lý do |
|---|---|---|---:|---|
| lease-agreement-01.pdf | lessee_address | address | 2 | GT chỉ có một dòng address (lessor); mẫu không có dòng địa chỉ lessee nên không có đáp án chuẩn cho lessee_address |

Slot chấm được theo loại tài liệu:

| Loại tài liệu | Số file | Query mỗi file | Slot chấm được |
|---|---:|---:|---:|
| lease-agreement | 4 | 14 | 55 |
| employment-contract | 3 | 18 | 54 |
| service-contract | 4 | 11 | 44 |
| sale-contract | 3 | 14 | 42 |
| staff-id-replacement | 4 | 7 | 28 |
| leave-application | 3 | 9 | 27 |
| payment-request | 3 | 8 | 24 |
| transfer-request | 3 | 8 | 24 |
| student-confirmation | 3 | 7 | 21 |
| Tổng | 30 | | 319 |

Chia theo trang: 266 slot nằm ở trang 1, 53 slot nằm ở trang 2. Slot trang 2 chỉ có ở employment-contract (21), lease-agreement (20) và sale-contract (12).

Chia theo số trang của file và cách gọi API:

| Nhóm | Số file | Slot chấm được | Cách gọi |
|---|---:|---:|---|
| File 1 trang (11 PDF + 9 JPG) | 20 | 168 | sync |
| File nhiều trang (PDF) | 10 | 151 | async |

10 file nhiều trang là employment-contract-01, 02, 03; lease-agreement-01, 02, 03, 04; sale-contract-01, 02, 03. Quy tắc gọi API, xử lý `Pages` và ghi chú lệch với backend hiện tại nằm ở mục 6 và mục 9.

## 3. Đối chiếu ground truth với query config

`benchmark/align_ground_truth.py` đọc `samples/ground-truth.csv` và `config/query-config.json`, kiểm tra khớp rồi xuất `benchmark/gt-aligned.csv` và `benchmark/alias-mapping.md`. Script không gọi AWS, không cache, không retry. Khi số lượng hoặc thứ tự lệch, script in file, vị trí, field và alias vào stderr, thoát mã 1 và không ghi file; script không tự đoán.

Quy tắc map alias: sau khi bỏ slot không chấm được đã khai báo ở bảng `UNSCORABLE`, lần xuất hiện thứ k của một field trong các dòng GT của file ứng với alias thứ k cùng field trong config, theo thứ tự khai báo. Script kiểm tra danh sách field theo vị trí phải khớp hoàn toàn; lệch một vị trí là dừng cả lần chạy.

Cột của `benchmark/gt-aligned.csv`: `file, doc_type, alias, occurrence_index, field, page, gt_raw, gt_normalized, comparison_mode, scorable, note`. Dòng không chấm được để trống `page`, `gt_raw`, `gt_normalized` và ghi lý do ở `note`.

Kết quả rà ngày 28/12/2026:

- 320 dòng, trong đó 1 dòng `scorable = no`.
- 31 nhóm (file, field) trùng tên, tổng 62 slot, ở 10 file thuộc 3 loại lease-agreement, sale-contract, service-contract. Theo field: address 10, company_name 7, tax_id 7, authorized_representative 7.
- Theo file: service-agreement-01, service-contract-01, 02, 03, sale-contract-01, 02, 03 mỗi file 4 nhóm, 8 slot; lease-agreement-02, 03, 04 mỗi file 1 nhóm, 2 slot (address).
- Một nhóm trùng giá trị hoàn toàn: `service-contract-02.pdf` / `company_name`, hai lần đều là "DONG DUONG LOGISTICS JOINT STOCK COMPANY". Vẫn map theo thứ tự xuất hiện; hai alias cùng field nên khi chấm FORMS phải so theo multiset (mục 7).
- 0 dòng có raw khác normalized; không có cặp giá trị GT nào chỉ khác hoa/thường hoặc khoảng trắng.
- Bảng map đầy đủ để người rà: `benchmark/alias-mapping.md`.
- `python benchmark/align_ground_truth.py --self-check` in "self-check ok: du lieu that 320/1/319; hoan doi field bao loi ngay" và thoát 0. Phép thử hoán đổi 2 field trong GT bị phát hiện ngay.

Đối chiếu nhanh với raw tuần 2 có sẵn trong `evidence/w2/sv1/raw/`:

- employment-contract-01.pdf: đủ 18/18 giá trị GT xuất hiện trong text các LINE (trang 1 và trang 2), nhưng raw chỉ trả 13/18 query, tất cả ở trang 1; 5 field trống đều nằm trang 2 (job_title, monthly_salary, probation_period, salary_payment_date, workplace).
- leave-application-02.pdf: 9/9 query có câu trả lời và khớp GT.

Raw tuần 2 chỉ có block QUERIES, không có KEY_VALUE_SET, nên confidence của FORMS chưa đối chiếu được từ bằng chứng cũ.

## 4. Chuẩn hoá và comparison_mode

Chuẩn hoá chung áp cho cả GT và câu trả lời dự đoán, theo thứ tự: NFKC, trim, gộp mọi khoảng trắng liên tiếp thành một dấu cách. Không bỏ dấu tiếng Việt, không đổi định dạng ngày, không đổi dấu phân cách tiền, không thêm hay bỏ dấu phẩy, không đổi hoa/thường tại bước này.

`gt_normalized` trong `gt-aligned.csv` chỉ chứa kết quả chuẩn hoá chung. Casefold chỉ áp lúc so sánh khi `comparison_mode = casefold`. Kết quả dự đoán cũng lưu cặp raw và normalized cạnh nhau để rà lại khi cần.

`comparison_mode` khai báo tường minh theo từng field trong `benchmark/align_ground_truth.py` (`EXACT_CASE_FIELDS`, `CASEFOLD_FIELDS`). Đây là nguồn chuẩn; thêm field mới phải khai báo mode trước khi chấm. 50 field chia 25 exact_case (153 slot) và 25 casefold (166 slot):

- `exact_case`: academic_year, account_number, amount, application_date, class, contract_number, date_of_birth, date_prepared, delivery_date, deposit, end_date, id_number, issue_date, leave_start_date, monthly_rent, monthly_salary, phone, phone_number, signing_date, start_date, student_id, tax_id, total_contract_value, total_goods_value, voucher_number.
- `casefold`: address, authorized_representative, business_name, company_name, contract_term, contract_type, current_department, current_position, delivery_address, department, description, faculty, full_name, job_title, number_of_leave_days, payment_date, payment_method, permanent_address, position, probation_period, reason, rent_payment_date, requested_department, salary_payment_date, workplace.

Mã, số điện thoại, mã số thuế, ngày, tiền dùng exact_case để bắt lỗi đổi số hoặc đổi ký tự. Tên riêng, địa chỉ, chức danh và câu chữ dùng casefold vì khác biệt hoa/thường không làm giá trị sai.

Trước khi chốt, bước in cặp gần đúng của script phải chạy: hai giá trị GT khác raw nhưng bằng nhau sau chuẩn hoá chung và casefold bị đưa ra rà. Khi rà, nếu một cặp chỉ khác hoa/thường hoặc khoảng trắng, hoặc một field cần đổi mode, sửa khai báo trong script rồi chạy lại trước khi đo. Lần rà hiện tại in "Cần rà: không có cặp giá trị GT nào chỉ khác hoa/thường hoặc khoảng trắng".

## 5. Phân loại và công thức

Mỗi slot chấm được xếp đúng một nhãn, không chấm điểm từng phần và không cho điểm gần đúng:

| Nhãn | Điều kiện |
|---|---|
| Đúng | Có giá trị trả lời và sau chuẩn hoá, so theo comparison_mode, bằng giá trị GT |
| Sai | Có giá trị trả lời nhưng khác giá trị GT |
| Trống | Không có kết quả (null), chuỗi rỗng, hoặc không tìm thấy |

`answered = correct + wrong`. Chuỗi trả về chỉ gồm khoảng trắng được tính là Trống.

Công thức trên 319 slot chấm được:

- Accuracy = correct / 319.
- Coverage = answered / 319.
- Độ đúng trên số đã trả lời = correct / answered; nếu answered = 0 ghi "-".

Mọi bảng và biểu thức đều in kèm tử số và mẫu số. Phần trăm làm tròn 1 chữ số. Mọi báo cáo đều mang dòng "320 slot cấu hình, 1 excluded, 319 chấm được".

Các bảng bắt buộc cho mỗi tính năng:

- Theo loại tài liệu: 9 dòng, cột correct, wrong, blank, answered, accuracy, coverage.
- Theo định dạng file: PDF (21 file) và JPG (9 file).
- Theo trang: trang 1 (266 slot) và trang 2 (53 slot); hoặc theo nhóm sync (168 slot) và async (151 slot).
- Theo field (mô tả thêm, không bắt buộc cho quyết định).

## 6. Chấm điểm Queries

### 6.1. Trích xuất câu trả lời từ raw response

Raw response của mỗi file được lưu lại (S3 và đĩa) ngay sau khi gọi API. Mọi bước chấm điểm chạy trên raw đã lưu, không gọi lại Textract khi đổi công thức chấm.

Quy tắc trích xuất bám theo `src/backend/query_parser.py`:

1. Lập chỉ mục block theo `Id`.
2. Lấy các block `QUERY` và `QUERY_RESULT`.
3. Ghép cặp `QUERY` với `QUERY_RESULT` qua `Relationships`: ưu tiên `QUERY` trỏ tới `QUERY_RESULT` trong `Relationships[].Ids`; nếu không có, lấy theo chiều ngược lại từ `QUERY_RESULT` trỏ tới `QUERY`. Mỗi `QUERY` nhận tối đa một `QUERY_RESULT`, mỗi `QUERY_RESULT` thuộc tối đa một `QUERY`. Không dùng fallback ghép theo thứ tự trang của bản console, vì run này chỉ ghi nhận response API thật có `Relationships`. Nếu raw thiếu `Relationships` ở cả hai chiều, ghi vào `parse_warnings`, không tự đoán cặp.
4. Alias lấy từ trường `Query.Alias` của block `QUERY`, chuẩn hoá bằng cách gộp khoảng trắng, trim và viết hoa (cùng phép chuẩn hoá `_norm` của backend) để so với alias trong `config/query-config.json`.
5. Text trả lời: ghép `Text` của các block con trong `Relationships` của `QUERY_RESULT`, theo đúng thứ tự `Ids` trong `Relationships` (type `CHILD`), bỏ qua block con có `BlockType = QUERY_RESULT`, nối bằng một khoảng trắng rồi chuẩn hoá chung theo mục 4. Nếu `Relationships` không có con nào, dùng `Text` của chính `QUERY_RESULT` (nếu có).
6. Confidence lấy từ `Confidence` của block `QUERY_RESULT` (thang 0-100). Trang của kết quả là `Page` của block `QUERY`.
7. Nhiều kết quả cho cùng alias (chỉ xảy ra khi một alias có nhiều block `QUERY`): chọn kết quả có confidence cao nhất; hoà confidence thì chọn trang nhỏ nhất.
8. Không có `QUERY_RESULT`, text rỗng sau khi nối, hoặc alias không nhận được câu trả lời: ghi Trống (`value = null`, `confidence = null`). Không dùng confidence 0 để biểu thị trống.

Kết quả mỗi alias được lưu tối thiểu các trường: `file`, `doc_type`, `alias`, `field`, `answer_raw`, `answer_normalized`, `confidence`, `page`, `query_block_id`, `result_block_id`, `gt_aligned` (theo `benchmark/gt-aligned.csv`).

### 6.2. Query gửi đi và quyết định `Pages`

Cấu hình lấy nguyên văn từ `config/query-config.json`: 96 query, 72 alias, phủ 50 field, alias theo từng loại tài liệu.

| Loại file | Số file | Đường gọi | Query tối đa mỗi file | Giới hạn Textract | Trường `Pages` gửi kèm |
|---|---|---|---|---|---|
| 1 trang (9 JPG + 11 PDF 1 trang) | 20 | Sync `AnalyzeDocument` | 11 (service-contract) | 15 | Bỏ trống, mặc định trang 1 |
| Nhiều trang (10 PDF 2 trang) | 10 | Async `StartDocumentAnalysis` | 18 (employment-contract) | 30 | `["*"]` cho mọi query |

Quyết định: với 10 PDF nhiều trang, mọi query gửi kèm `Pages: ["*"]`. Lý do và phạm vi ảnh hưởng:

- Theo tài liệu AWS cho `Query.Pages`, nếu không truyền `Pages` thì mặc định là `["1"]`. `Pages` là trường của từng query trong `QueriesConfig.Queries`, không phải tham số cấp API. Giá trị `["*"]` cho Textract tìm trên mọi trang của tài liệu.
- Backend hiện tại (`_queries_for`, `src/backend/handler.py:174`) chỉ gửi `Text` và `Alias`, không gửi `Pages`.
- Bằng chứng raw tuần 2 `evidence/w2/sv1/raw/7ec1508f-bb5e-47c5-a7c6-812c5cd76279.json` (employment-contract-01.pdf, 2 trang, 18 query): 18 block `QUERY` và 13 block `QUERY_RESULT` đều nằm ở trang 1. Trang 2 có 16 `LINE`, 88 `WORD` nhưng không có `QUERY` nào. 5 field nằm ở trang 2 trả về null: `job_title`, `monthly_salary`, `probation_period`, `salary_payment_date`, `workplace`, dù giá trị có trong text trang 2.
- Với `Pages: ["*"]`, benchmark đo năng lực Queries trên toàn tài liệu dài nhiều trang. Kết quả này khác hành vi async hiện tại của backend ở 53 slot trang 2 thuộc 10 file nhiều trang (employment-contract 21, lease-agreement 20, sale-contract 12). Sửa backend là việc riêng, ngoài Task 1; protocol ghi rõ khác biệt để báo cáo không quy kết sai cho mô hình Queries.
- Với `Pages: ["*"]`, mỗi trang nhận đúng số query của file: tối đa 18 trên async (≤ 30) và tối đa 11 trên sync (≤ 15), nên không vượt giới hạn kể cả khi nhân theo số trang.

Cùng lưu ý định tuyến: backend hiện tại đưa mọi PDF sang async (`MODE_BY_TYPE`, `src/backend/handler.py:38`). Benchmark chia theo số trang theo plan: PDF 1 trang gọi sync. Ghi vào `docs/benchmark/protocol.md` và báo cáo để người đọc không nhầm đường sync của PDF 1 trang là đường đi hiện tại của ứng dụng.

## 7. Chấm điểm FORMS

FORMS chạy trên đúng 30 file, đúng mẫu số 319 slot scorable của `benchmark/gt-aligned.csv`. Đường gọi chia theo số trang như mục 6.2: 20 file 1 trang gọi sync `AnalyzeDocument` với `FeatureTypes = ["FORMS"]`; 10 file nhiều trang gọi async `StartDocumentAnalysis` với `FeatureTypes = ["FORMS"]`. Raw lưu như mục 6.1, chấm offline.

### 7.1. Đọc KEY và VALUE

- Ghép text key: lấy các block con `WORD` của block `KEY_VALUE_SET` loại `KEY` theo đúng thứ tự `Ids` trong `Relationships` type `CHILD`, nối bằng một khoảng trắng, chuẩn hoá NFKC, trim, gộp khoảng trắng, bỏ dấu `:` ở cuối (sau khi trim), rồi lowercase. Đây là `key_normalized` dùng để tra bảng.
- Ghép text value: lấy các block con `WORD` của block `KEY_VALUE_SET` loại `VALUE` theo thứ tự `Ids` trong `Relationships` type `CHILD`, nối bằng một khoảng trắng, chuẩn hoá chung theo mục 4. Không bỏ dấu `:` ở value.
- Cặp KEY-VALUE: `KEY_VALUE_SET` loại `KEY` trỏ tới `KEY_VALUE_SET` loại `VALUE` qua `Relationships` type `VALUE`. Không ghép theo hình học.
- Đếm riêng: `KEY` không có `VALUE`; `VALUE` không có `KEY`. Hai nhóm này vào bảng lỗi cấu trúc, không tính vào đúng/sai/trống.
- Thứ tự `Ids` trong `Relationships` được dùng thay vì sắp theo toạ độ, vì Textract trả `CHILD` đúng thứ tự từ trái sang phải, trên xuống dưới trong vùng key/value. Khi có raw FORMS ở Task 3, bước đầu kiểm với 5 cặp đầu mỗi file xem text ghép có khớp nhãn trong `forms-key-map.csv` không; nếu lệch, dừng và ghi vào `parse_warnings`.

### 7.2. Bảng map key → field

Bảng tường minh: `benchmark/forms-key-map.csv`, cột `label_raw,key_normalized,field`, 50 dòng. Dựng từ 111 cặp `kv` trong `samples/make_samples.py`, gộp các biến thể nhãn in ra (ví dụ `Company name:` và `Business name:`) về đúng 50 field slug của ground truth. Kiểm tra 1:1: 50 `key_normalized` duy nhất, ánh xạ tới 50 field duy nhất.

- Key chuẩn hoá có trong bảng: gán field theo bảng.
- Key chuẩn hoá không có trong bảng: ghi vào `unmapped_keys` (kèm file, trang, block Id, text key, text value, confidence), báo riêng trong kết quả. Không bao giờ tính là đúng, không gán đoán theo tên gần giống.
- Một key map tới field không thuộc loại tài liệu đó (ví dụ key `Monthly rent:` trên service-contract): vẫn ghi vào `unmapped_keys` với lý do `field_not_in_doc_type`, không tính đúng, không tính sai.

### 7.3. Ghép field trùng tên

31 nhóm `(file, field)` có nhiều hơn một slot trong `gt-aligned.csv` (62 dòng, 10 file, 3 loại: lease-agreement 3 nhóm, sale-contract 12, service-contract 16). Quy tắc:

1. Với mỗi `(file, field)`, tạo đa tập GT gồm các slot scorable (bỏ slot `scorable = no`), mỗi slot giữ `occurrence_index`, `gt_normalized`, `comparison_mode`.
2. Tạo đa tập cặp FORMS đã map về field đó, mỗi cặp giữ `key_raw`, `value_raw`, `value_normalized`, `key_confidence`, `value_confidence`, `page`, `key_top`, `key_left`, `block_id`.
3. Ghép chính xác trước: với mỗi cặp, nếu tồn tại slot GT chưa ghép có giá trị bằng nhau theo `comparison_mode` (exact_case: bằng nguyên chuỗi; casefold: casefold rồi so), ghép cặp đó với slot có `occurrence_index` nhỏ nhất. Lặp tới khi không còn cặp khớp chính xác.
4. Phần còn lại: sắp slot GT theo `occurrence_index` tăng dần, sắp cặp FORMS theo `(page, key_top, key_left, block_id)` tăng dần, ghép lần lượt theo thứ tự.
5. Slot GT không còn cặp nào: Trống. Cặp FORMS dư không còn slot: ghi `extra_pairs`, không tính đúng.
6. Lưu file ghép `benchmark/forms-pairs.csv`: `file`, `doc_type`, `field`, `occurrence_index`, `page`, `key_raw`, `key_normalized`, `value_raw`, `value_normalized`, `key_confidence`, `value_confidence`, `block_id`, `pair_source` (`exact` hoặc `order`), để rà tay mọi cặp `pair_source = order`.

Trường hợp đã biết: `service-contract-02.pdf`, field `company_name`, GT có hai dòng cùng giá trị `DONG DUONG LOGISTICS JOINT STOCK COMPANY`. Hai slot được ghép với hai cặp FORMS có field `company_name`; nếu chỉ có một cặp, slot còn lại là Trống.

### 7.4. Phân loại và coverage FORMS

- `answered`: slot scorable có cặp KEY-VALUE map đúng field và value không rỗng sau chuẩn hoá.
- `coverage = answered / 319`.
- `correct`, `wrong`, `blank` phân loại theo mục 5, dùng đúng giá trị `gt_normalized` và `comparison_mode` của slot đã ghép.
- `unmapped_keys`, `extra_pairs`, KEY không VALUE, VALUE không KEY báo thành bảng riêng, không đưa vào tử/mẫu của coverage, accuracy.

### 7.5. Confidence FORMS

Không giả định trước. Bước đầu của lần chấm FORMS kiểm tra trên raw thực tế:

- Các block `KEY_VALUE_SET` (cả KEY và VALUE) có trường `Confidence` không, và giá trị có nằm trong thang 0-100 không.
- Block `WORD` con có `Confidence` không.

Nếu cả `KEY_VALUE_SET` loại KEY và VALUE đều có `Confidence`: `key_confidence` = `Confidence` của block KEY, `value_confidence` = `Confidence` của block VALUE, `pair_confidence = min(key_confidence, value_confidence)`. Lưu cả ba cột.

Nếu schema khác dự kiến, thiếu `Confidence` ở KEY hoặc VALUE, hoặc giá trị ngoài 0-100: dừng bước confidence FORMS, ghi file bằng chứng raw (đường dẫn, block Id, trường có/không), báo `"không so sánh được"` trong báo cáo. Không thay bằng confidence của WORD, không tự tính heuristic, không bịa số. Dữ liệu tuần 2 chỉ có raw Queries nên chưa biết trước kết quả kiểm tra này.

## 8. Phân tích confidence

Phạm vi: chỉ trên slot scorable đã trả lời (`answered = 1`) và có confidence khác null. Slot Trống không vào mẫu số của mục này. Tính riêng cho Queries và FORMS (FORMS chỉ khi mục 7.5 xác nhận có `pair_confidence`). Nhóm đúng và nhóm sai tách theo phân loại mục 5.

Ngưỡng 80: lấy từ mặc định ứng dụng `LOW_CONFIDENCE_THRESHOLD = int(os.environ.get("LOW_CONFIDENCE_THRESHOLD") or 80)` tại `src/backend/handler.py:30` và ngữ nghĩa confidence trong `docs/architecture/api-contract.md:224`: thang 0-100; value null hoặc confidence null nghĩa là không tìm thấy; confidence 0 là giá trị thật, khác không tìm thấy. Ngưỡng dùng ở đây là 80 theo mặc định, không đổi env khi chạy benchmark.

| Chỉ số | Ký hiệu | Tử | Mẫu |
|---|---|---|---|
| Số câu đã trả lời | n | | số slot answered có confidence |
| Mean confidence nhóm đúng | mean_correct | tổng confidence các câu đúng | số câu đúng đã trả lời |
| Median confidence nhóm đúng | median_correct | | số câu đúng đã trả lời |
| Mean confidence nhóm sai | mean_wrong | tổng confidence các câu sai | số câu sai đã trả lời |
| Median confidence nhóm sai | median_wrong | | số câu sai đã trả lời |
| Tỷ lệ câu sai có confidence ≥ 80 | false_high_rate | số câu sai có confidence ≥ 80 | tổng số câu sai đã trả lời |
| Tỷ lệ câu đúng có confidence < 80 | missed_low_rate | số câu đúng có confidence < 80 | tổng số câu đúng đã trả lời |

- Nhóm rỗng (ví dụ không có câu sai nào): ghi `-`, không ghi 0.
- Báo mean, median, min, max confidence cho toàn bộ câu answered; nếu mẫu nhỏ (n < 30), ghi kèm n để người đọc thấy độ bất định.
- Đây là kiểm tra sơ bộ trên 30 mẫu tổng hợp, mỗi loại tài liệu 3-4 file. Kết quả chỉ định hướng, không đủ kết luận ngưỡng 80 dùng được làm cảnh báo thực tế.
- Nếu FORMS không có `pair_confidence`: ghi nguyên văn "không so sánh được" ở ô FORMS của bảng confidence và giữ phần Queries.

## 9. Latency

### 9.1. Cách đo

- Đo phía client bằng `time.perf_counter()` (đồng hồ đơn điệu), ghi `t_start`, `t_end` cho từng file, đơn vị giây, còn lưu timestamp UTC để đối chiếu.
- Loại khỏi số đo: thời gian đọc file, ký URL S3, upload S3, thời gian chuyển file từ kho mẫu, thời gian khởi tạo client SDK. Các bước này chạy xong trước `t_start`.
- Sync, 20 file 1 trang (9 JPG + 11 PDF 1 trang): `t_start` ngay trước lệnh `AnalyzeDocument`, `t_end` khi nhận xong response trọn vẹn. `latency = t_end - t_start`.
- Async, 10 PDF nhiều trang: `t_start` ngay trước `StartDocumentAnalysis`, `t_end` khi `JobStatus = SUCCEEDED` và đã lấy hết block, gồm mọi lần gọi `GetDocumentAnalysis` theo `NextToken` và lần gọi lấy kết quả cuối. `latency = t_end - t_start`.
- Poll async: gọi ngay lần đầu sau khi start, sau đó `sleep` cố định 1 giây giữa các lần gọi. Độ phân giải latency async khoảng 1 giây cộng thời gian gọi API cuối; ghi rõ trong báo cáo.
- Mỗi file gọi đúng một lần, không retry trong số đo latency. Lỗi xảy ra thì file đó ghi vào bảng lỗi riêng, không đưa vào thống kê latency, và không gọi lại để lấp chỗ.
- Mỗi feature đo riêng: Queries ở Task 2, FORMS ở Task 3, cùng 30 file, cùng điều kiện máy, cùng vùng AWS. Không so sánh trực tiếp latency giữa hai feature nếu hai lần đo cách nhau nhiều ngày mà không ghi thời điểm đo; ghi thời điểm đo cạnh bảng.
- Không gọi AWS để dò schema trước khi đo. Nếu buộc phải gọi thử để kiểm parser, ghi thành lần đo riêng có nhãn `probe`, không đưa vào bảng latency benchmark.

### 9.2. Bảng báo cáo

| Nhóm | n | Mean (s) | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|
| Sync, 1 trang (Queries) | | | | | |
| Async, nhiều trang (Queries) | | | | | |
| Sync, 1 trang (FORMS) | | | | | |
| Async, nhiều trang (FORMS) | | | | | |

- Báo mean, median, min, max riêng cho sync và async; n mỗi nhóm là 20 và 10 nếu không có file lỗi.
- Mỗi dòng bảng Queries ghi số file, thời điểm đo, vùng AWS. FORMS điền vào các dòng tương ứng ở Task 3.
- File lỗi (ThrottlingException, lỗi định dạng, timeout) liệt kê bảng riêng: file, bước lỗi, mã lỗi, thông điệp, đã gọi bao nhiêu lần.
- Ghi chú định tuyến: backend hiện tại đưa mọi PDF sang async (`MODE_BY_TYPE`, `src/backend/handler.py:38`). Benchmark chia theo số trang (PDF 1 trang gọi sync) theo plan. Dòng "Sync, 1 trang" của PDF trong bảng là số liệu của benchmark, không phải đường đi hiện tại của ứng dụng với PDF.
- Load test nhỏ: chạy sau cùng, dùng 5 request đồng thời trên file 1 trang, báo riêng, không gộp vào bảng latency tuần tự. Mốc dừng và cách xử lý ThrottlingException theo mục quy trình chạy và kịch bản lỗi.

## 10. Quy trình chạy và chấm điểm offline

Toàn bộ lần đo dùng một region cố định và ghi region thực tế vào metadata kết quả. Repo chưa cấu hình region cố định trong backend hay infra; evidence tuần 2 chạy ở `us-east-1`, nên protocol chỉ bắt ghi đúng region đã dùng và không đổi region giữa các file.

Script benchmark (Task 2 và Task 3, đặt trong `benchmark/`) gọi trực tiếp AWS Textract với query config hiện có trong `config/query-config.json` và file gốc trong `samples/`. Không sửa `samples/`, mỗi file chạy đúng một lần cho mỗi feature.

Mỗi raw response lưu hai bản: một bản trên S3 và một bản local trong repo. Bản raw ghi kèm:

| Trường metadata | Nội dung |
|---|---|
| `feature` | `QUERIES` hoặc `FORMS` |
| `file` | tên file trong `samples/` |
| `region` | region thực tế đã gọi |
| `started_at`, `finished_at` | thời điểm gọi và nhận kết quả |
| job metadata | `JobId`, `JobStatus`, số trang, thời gian poll với async |
| phân trang | async: đã lấy đủ mọi trang `NextToken` của `GetDocumentAnalysis`; sync: `AnalyzeDocument` trả trọn response, không có `NextToken` |

Chấm điểm chạy offline từ raw đã lưu cộng `benchmark/gt-aligned.csv` và `benchmark/forms-key-map.csv`. Khi đổi công thức hay cách chấm thì chấm lại từ raw, không gọi lại Textract, theo tinh thần `docs/PROJECT-NOTES.md:148`. Khi sửa ground truth hay alias trong config thì chạy lại `python benchmark/align_ground_truth.py` rồi rà lại, không sửa tay `benchmark/gt-aligned.csv`.

Script chấm xuất hai thứ: CSV từng slot (mỗi dòng một slot `(file, alias)` với kết quả đúng/sai/trống, giá trị trả về, confidence, thời gian) và bảng tổng hợp theo loại tài liệu, theo feature và theo field. Cùng một script chấm dùng được cho cả Queries và FORMS, phần đọc raw chỉ khác nhau ở bước trích answer.

## 11. Kịch bản lỗi và tải thử nhỏ

Các kịch bản lỗi định trước để Task 2 có số liệu ghi. Input thử tạo ngoài `samples/`, không đụng vào 30 file benchmark.

| Kịch bản | Input thử | Cần ghi |
|---|---|---|
| Sai định dạng | file `.txt`, hoặc file đổi đuôi sang `.pdf` nhưng nội dung không phải PDF/PNG/JPEG | mã lỗi AWS/HTTP, message, thời điểm |
| File rỗng | file 0 byte | mã lỗi AWS/HTTP, message, thời điểm |
| Vượt giới hạn sync | PDF nhiều trang gửi vào `AnalyzeDocument` sync | mã lỗi AWS/HTTP, message, thời điểm |
| Vượt giới hạn query | cấu hình quá 15 query sync hoặc quá 30 query async mỗi trang | mã lỗi AWS/HTTP, message, thời điểm |

Kết quả lỗi đếm riêng, không đưa vào 30 file benchmark và không đưa vào bảng latency. Số lần gọi thử giữ ở mức tối thiểu, mỗi kịch bản một lần, để không tốn credit.

Tải thử nhỏ chạy sau khi đã đo xong 30 file tuần tự. Một lượt gồm 5 request đồng thời, chọn 5 file 1 trang dùng sync để tránh nhiễu thời gian poll async. Ghi wall time cả lượt, latency từng request và số lỗi. Gặp `ThrottlingException` hoặc HTTP 429 thì dừng ngay, ghi rõ request nào lỗi, không retry vòng lặp. Không vượt quota phòng Lab. Số liệu lượt này chỉ để mô tả, không dùng suy rộng (xem mục 12).

## 12. Giới hạn của phép đo

- 30 tài liệu tổng hợp bằng tiếng Anh, 9 loại, sinh bởi `samples/make_samples.py`; không đại diện phân bố tài liệu thật.
- n = 30 nhỏ, phân tích mô tả, không kiểm định thống kê, không suy rộng ra ngoài 30 mẫu.
- Một region, một tài khoản AWS; hành vi Textract có thể đổi theo thời điểm.
- Latency phụ thuộc mạng và máy client; async có độ phân giải poll 1 giây.
- Benchmark gọi trực tiếp Textract, không qua API Gateway và Lambda, nên không gồm overhead ứng dụng.
- PDF 1 trang gọi sync trong benchmark, khác định tuyến hiện tại của backend (backend đưa mọi PDF sang async).
- Chưa gọi AWS để dò schema FORMS; confidence FORMS có thể không so sánh được với Queries.
- Rà ground truth tự động ở phần số lượng và thứ tự; đối chiếu bằng mắt mới dừng ở 2 raw tuần 2 và một vài file mẫu.

## 13. Kết quả rà ground truth và các điểm đã chốt

Lệnh `python benchmark/align_ground_truth.py` in ra `320 slot cấu hình, 1 excluded, 319 chấm được` và ghi `benchmark/gt-aligned.csv` 320 dòng cùng `benchmark/alias-mapping.md`.

| Hạng mục rà | Kết quả |
|---|---|
| Slot cấu hình | 320 |
| Slot chấm được | 319 |
| Slot loại | 1: `lease-agreement-01.pdf` / `lessee_address` (GT chỉ có một dòng address lessor, mẫu không có dòng địa chỉ lessee) |
| Nhóm `(file, field)` trùng tên | 31 nhóm, 10 file, 3 loại (lease-agreement, sale-contract, service-contract), 62 slot |
| Nhóm trùng giá trị hoàn toàn | 1: `service-contract-02.pdf` / `company_name`, hai lần cùng `DONG DUONG LOGISTICS JOINT STOCK COMPANY` |
| Raw khác normalized | 0 dòng |
| Cặp GT chỉ khác hoa/thường hoặc khoảng trắng | không có |
| `--self-check` | đạt; hoán đổi field báo lỗi ngay |

Đối chiếu raw tuần 2: `employment-contract-01.pdf` có đủ 18/18 giá trị GT trong text nhưng 13/18 query trả lời, chỉ ở trang 1 (xem mục 6); `leave-application-02.pdf` trả lời 9/9.

Các điểm đã chốt:

- Slot unscorable loại khỏi mẫu số (N = 319), không sửa `samples/` để bù.
- FORMS chấm theo cặp key và value, dùng `benchmark/forms-key-map.csv`.
- Không gọi AWS để dò schema FORMS trong Task 1.
- Ngưỡng 80 chỉ kiểm tra sơ bộ.
- Queries trên PDF nhiều trang trong benchmark gửi `Pages: ["*"]`.

File Task 1 tạo:

- `benchmark/align_ground_truth.py`
- `benchmark/gt-aligned.csv`
- `benchmark/alias-mapping.md`
- `benchmark/forms-key-map.csv`
- `docs/benchmark/protocol.md`
