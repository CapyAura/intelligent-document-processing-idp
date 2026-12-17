# AI log - SV1: Huỳnh Thuyên Nam (24110109)

Copy nguyên bảng vào form báo cáo tuần trên portal. Ghi ngay sau mỗi lần dùng AI, đừng để cuối tuần nhớ lại, vì form đòi prompt gốc.

- Prompt dán nguyên văn, kể cả prompt viết sai rồi sửa.
- Cột "Phần AI tạo ra" ghi ngắn: file nào, hàm nào, đoạn nào.
- Cột "Đã sửa gì" phải nói được đã kiểm tra bằng gì: chạy test, so output, xem trong console.
- Tuần nào không dùng AI thì ghi "Không dùng AI" để khỏi bỏ trống.
- Từ 11/12/2026: prompt tạo hoặc sửa file được chèn thành một dòng ngay khi gửi. Prompt trao đổi ngắn (hỏi đáp, hướng dẫn console, soạn email) đã lược khỏi bảng, không ghi vào báo cáo. Cột "Đã sửa gì" SV1 tự điền, AI không điền thay.

## Tuần 1 (04/12 - 11/12)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| 10/12/2026 | Codex / GPT-6 | **Cần thay bằng prompt nguyên văn từ chat ngày 10/12 trước khi nộp** (dòng này hiện chỉ là tóm tắt, không phải prompt đầy đủ). | Bổ sung phần đánh giá readiness/giới hạn Textract trong `docs/PROJECT-NOTES.md`; chỉnh khuyến nghị async polling trong `docs/TASKS.md`. | Đối chiếu nội dung repo và AWS Textract docs; SV1 cần chép lại prompt gốc và xác nhận nội dung AI đã rà. |  |
| 11/12/2026 | Codex / GPT-6 | rà soát lại toàn bộ repo, đặc biết là phần task, tôi muốn bạn dẫn chứng task từ trong đó ra làm đúng cái mà yêu cầu gốc, mỗi task trích dẫn đúng chỗ yêu cầu gốc | Tạo `docs/reference/PROJECT-BRIEF.md`; gắn căn cứ B/G/D cho từng task trong `docs/TASKS.md`; cập nhật readiness/Onboarding; bổ sung quota, cleanup mỗi phiên, security/encryption, đo latency/tải thử và cấu trúc báo cáo; ghi blocker ngôn ngữ Textract. | So từng trích đoạn với brief người dùng dán và locator trong rubric DOCX; kiểm tra language support trên AWS docs; thành viên nhóm cần tự đọc, xác nhận trích dẫn và Project No trước khi nộp. |  |
| 11/12/2026 | Claude Code (VS Code) | `bỏ SV2, đó là teammate tôi, note lại tôi là task SV1, project no note lại thôi, hiện tại chưa có` | Tách kế hoạch tuần 1 còn phần SV1; ghi Project No là chưa có | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `tạo nhánh rồi commit và push nếu nó là riêng task tôi, còn nếu để SV2 dùng nữa thì push main rồi tạo nhánh` | Commit tài liệu dùng chung lên `main` (`9a9fd25`); commit `config/query-config.json` và `config/check_query_config.py` lên nhánh `sv1/query-config` (`fe830c0`) | SV1 tự điền | `9a9fd25`, `fe830c0` |
| 11/12/2026 | Claude Code (VS Code) | `ok giờ làm phần bạn đi, để tôi làm phần tôi` | Tạo `docs/architecture/architecture-v1.md`: sơ đồ Mermaid, bảng chọn dịch vụ, checklist console | SV1 tự điền | `97f74b0` |
| 11/12/2026 | Claude Code (VS Code) | `## Quyết định VPC: không dùng, tôi thấy đang cấn, vì trong D:\UTE\CLO\Final_Project\docs\reference\PROJECT-BRIEF.md mục B4 có ghi set up the foundation (VPC/IAM LabRole/S3...), nếu không dùng VPC thì đâu có thỏa mãn yêu cầu gốc: là set up the foundation đâu, hay bạn dùng cái khác thay thế VPC rồi` | Sửa mục VPC trong `architecture-v1.md` thành "không tạo VPC riêng"; commit local `9b6e919`, chưa push | SV1 tự điền | `9b6e919` (local) |
| 11/12/2026 | Claude Code (VS Code) | `Mỗi khi tôi gửi prompt thì bạn tự động note vào sv1.md trong ai-log, Phần tôi làm, đoạn vào Lab là ở đâu, ghi rõ ra` | Chèn các dòng log này và mục "Phần SV1 tự làm, bước nào phải vào AWS Lab" bên dưới | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `Note cái AWS lab này lại, vì mình sẽ dùng cái này` (kèm nguyên văn trang Readme của Learner Lab, cập nhật 2025-06-24; prompt tôi gửi chỉ có một câu, phần Readme là tài liệu tôi dán theo) | Tạo `docs/reference/learner-lab-readme.md` lưu nguyên văn Readme; cập nhật mục 2 `docs/PROJECT-NOTES.md`: IAM cho phép service-linked role, môi trường long-lived, budget cập nhật 8 đến 12 giờ, CloudShell có sẵn CLI/boto3/credential, tài nguyên nền có sẵn trong account, Textract không có ghi chú "can assume the LabRole", NAT Gateway bị xếp vào nhóm đốt budget | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `Ủa từ từ, tôi đang cấn là làm sao tôi và teamates kết nối được với nhau trong khi mỗi người là 1 account id khác nhau` | Giải thích account Learner Lab là sandbox độc lập, không nối chung được; đề xuất mô hình deploy song song từ cùng một repo, chốt một account để demo, và dùng API contract làm điểm nối giữa backend và web; không sửa file | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `Tôi không thấy folder evidence nên tôi lưu ở trong Final_Project` (kèm ảnh trang Tags của bucket web) | Tạo `evidence/w1/sv1/` và chuyển `04-s3-web.pdf` từ thư mục gốc vào đó; nêu tên 3 ảnh evidence còn thiếu | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 gửi 4 ảnh, không kèm chữ: Summary `LabRole` + trust policy dòng 1–22, 23–45, 45–66) | Đọc trọn danh sách principal: 52 service, không có `textract.amazonaws.com`, có `sns.amazonaws.com` và `sqs.amazonaws.com`; sửa `docs/architecture/architecture-v1.md` sang phương án B (bỏ SNS/SQS, thêm Lambda poll gọi `GetDocumentAnalysis`), ghi kết quả trust policy và VPC ID vào checklist; không commit | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `tôi gửi bạn hình bạn tự thêm evidence được không` | Trả lời được, kèm điều kiện (ảnh gốc chụp toàn màn hình, không crop); chép 4 ảnh `LabRole` đã gửi từ thư mục tạm của chat vào `evidence/w1/sv1/` thành `01a`–`01d`; nêu 3 ảnh còn thiếu và file `01-labrole-trust.png` thực chất là PDF | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `hình 03 không có cái này Block Public Access (4 dòng On)` (kèm ảnh trang Subnets) | Chép ảnh Subnets thành `02-vpc-default.png`; sửa lại đường đi trong console: Block Public Access nằm ở tab Permissions của bucket chứ không phải Properties, 4 ô chỉ hiện sau khi bấm Edit | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 gửi 2 ảnh, không kèm chữ: tab Permissions của `idp-docs` với `Block all public access: On`; tab Tags của `idp-web`) | Chép thành `03-s3-docs.png` và `04-s3-web.png`; xác nhận ảnh Tags khớp `Owner=nam`, `Project=idp-textract`; chỉ cách bung 4 dòng Block Public Access bằng mũi tên "Individual Block Public Access settings for this bucket" nếu muốn chụp lại | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `tôi xóa rồi, nãy bạn đề phương án tạo contract gì đấy làm luôn đi, cho tôi plan bạn định xử lý như thế nào đi` | Tạo `docs/architecture/api-contract.md` bản nháp v0.1 (endpoint, body, mã trạng thái, enum, envelope lỗi, phần nào của SV2 cần ký), kèm kế hoạch 4 bước | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 dán nguyên một đoạn góp ý 5 điểm về `docs/architecture/api-contract.md`, không kèm chữ của SV1; nguyên văn ở mục "Đoạn góp ý dán ngày 11/12" cuối trang) | Sửa `api-contract.md` lên v0.2: thêm CORS cho bucket tài liệu, bỏ giả định file đi qua API Gateway (413 do `HeadObject` sinh ra, thêm `UPLOAD_NOT_FOUND`, `UNSUPPORTED_TYPE`), chốt ai gọi Lambda poller và điều kiện được trả 202, sync trả 200, tách route bắt buộc khỏi tùy chọn, thêm `maxUploadBytes` và `web/config.sample.js` | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `gỡ đi cho vào gitignore` | Gỡ 7 ảnh `evidence/w1/sv1/` khỏi git bằng `git rm -r --cached` (file vẫn còn trên máy), thêm `evidence/` vào `.gitignore`, commit và push | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `commit và push đi để SV2 bổ sung api-contact` | Commit phần bỏ `mode` khỏi `config/`, rồi commit phần docs: `api-contract.md` v0.7, `architecture-v1.md`, `TASKS.md`, `PROJECT-NOTES.md`, `sv1.md`, `learner-lab-readme.md`, thư mục `evidence/w1/sv1/`; push `main` lên `origin` | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `merge đi` | Merge nhánh `sv1/query-config` vào `main` (merge commit `b44ac21`, chỉ đụng `config/`, không xung đột với working tree đang sửa docs). Sau merge xoá 9 dòng `"mode"` khỏi `config/query-config.json` theo mục "Sync hay async" của hợp đồng, sửa `config/check_query_config.py` suy mode từ đuôi file của từng loại (toàn PDF thì so hạn mức async 30, có ảnh thì so hạn mức sync 15) thay vì đọc `spec["mode"]`, chạy lại `python config/check_query_config.py` sạch; cập nhật câu nói config còn ở nhánh phụ trong `api-contract.md` dòng 14 và 24, `TASKS.md` dòng 45, `PROJECT-NOTES.md` dòng 179. Chưa commit phần xoá `mode`, chưa push | SV1 tự điền | `b44ac21` (local, chưa push) |
| 11/12/2026 | Claude Code (VS Code) | (SV1 dán nguyên một đoạn góp ý vòng 6, không kèm chữ của SV1; nguyên văn ở mục "Đoạn góp ý vòng 6 dán ngày 11/12" cuối trang) | Kiểm chứng: bước 3 chỉ xoá `jobId` và `lockUntil`, trong khi schema hứa `fields` là `null` lúc `ANALYZING`, nên chạy lại từ `DONE`/`FAILED` còn để lại kết quả và `error` cũ, làm hỏng điều kiện nhận `INTERRUPTED` ở `GET`. Sửa `api-contract.md` lên v0.7: bước 3 xoá thêm `fields`, `pageCount`, `error` kèm lý do; câu mô tả lúc đang chạy nói rõ cả ba chưa có mặt | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 dán nguyên một đoạn góp ý vòng 5, không kèm chữ của SV1; nguyên văn ở mục "Đoạn góp ý vòng 5 dán ngày 11/12" cuối trang) | Sửa `api-contract.md` lên v0.6: tách mã lỗi nhánh sync (`TEXTRACT_FAILED`) khỏi nhánh async khởi tạo job hỏng (`INTERNAL`); bỏ cam kết "item đã được đặt FAILED" khi chính DynamoDB ghi hỏng, nêu rõ hai thứ còn cứu được là 409 và đồng hồ 15 phút; sửa `architecture-v1.md` dòng 62 từ "hạn chót duy nhất 30 phút" thành hai mốc 15/30 phút | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 dán nguyên một đoạn góp ý vòng 4, không kèm chữ của SV1; nguyên văn ở mục "Đoạn góp ý vòng 4 dán ngày 11/12" cuối trang) | Sửa `api-contract.md` lên v0.5: bỏ TIFF khỏi danh sách định dạng được nhận cho khớp bảng mã lỗi 415, kéo theo nhãn trong `architecture-v1.md`; mô tả `INTERRUPTED` là phục hồi chung cho lượt analyze bị ngắt ở cả hai nhánh chứ không riêng bước 5; viết lại câu "hạn chót chỉ có một" thành hai mốc riêng (15 phút phục hồi, 30 phút timeout job) | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 dán nguyên một đoạn góp ý 3 điểm nữa, không kèm chữ của SV1; nguyên văn ở mục "Đoạn góp ý vòng 3 dán ngày 11/12" cuối trang) | Kiểm chứng: `config/query-config.json` chỉ có trên nhánh `sv1/query-config`, không có trên `main`; bộ mẫu có 21 PDF và 9 JPG nên `mode` là thuộc tính của file chứ không phải của `documentType`. Sửa `api-contract.md` lên v0.4: bỏ `mode` theo loại, sync chỉ nhận PNG/JPEG, PDF/TIFF luôn async, bỏ đường đoán "nhiều trang" từ lỗi Textract; thêm trạng thái `INTERRUPTED` cho trường hợp `ANALYZING` quá 15 phút mà thiếu `jobId`; ghi rõ config nằm ở nhánh nào trong contract, `TASKS.md`, `PROJECT-NOTES.md`; sửa nhãn hai mũi tên Textract trong `architecture-v1.md` | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | (SV1 dán nguyên một đoạn góp ý 5 điểm nữa, không kèm chữ của SV1; nguyên văn ở mục "Đoạn góp ý vòng 2 dán ngày 11/12" cuối trang) | Sửa `api-contract.md` lên v0.3: tách `mode` thành kế hoạch và thực tế, bỏ Lambda poller riêng và cho chính `GET` hỏi kết quả bằng lease trên DynamoDB nên không cần quyền `lambda:InvokeFunction`, thay mốc poll bằng hạn chót 30 phút, ghi trạng thái theo thứ tự không để tài liệu kẹt ở `ANALYZING`; sửa `architecture-v1.md`: bỏ hộp `Lambda poll`, còn 1 function API | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `đọc SV2-DECISION đi` | Đọc `SV2-DECISIONS.md`, đối chiếu với `api-contract.md` v0.7 và `ONBOARDING.md`: chốt stage `prod`, ba route bắt buộc, schema item DynamoDB, CORS hai nơi, web đặt ở `src/web/`; nêu hai chỗ lệch cần SV1 sửa trong contract (đường dẫn `web/` → `src/web/`, câu "ba trường đầu là nội bộ" khi liệt kê bốn trường); không sửa file | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `sủa luôn đi, và check tiến độ tuần 1 đã xong chưa` | Sửa `api-contract.md` lên v0.8 theo ba chỗ lệch đã nêu: đường dẫn `web/` → `src/web/`, câu "ba trường đầu là nội bộ" → "cả bốn trường này", thay mục "Phần cần SV2 chốt (chặn code)" bằng bốn quyết định SV2 đã chốt; thêm dòng changelog v0.8. Rà tiến độ tuần 1: đối chiếu `TASKS.md`, `architecture-v1.md`, `samples/`, `config/`, `evidence/` | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `trong ai-log, sv1.md có nhiều prompt khá dư thừa chỉ giữ lại những thứ trọng tâm thôi` | Lược bảng tuần 1 từ 41 còn 26 dòng: bỏ dòng trùng lặp v0.2 và 14 dòng trao đổi ngắn không tạo/chỉnh file (hướng dẫn console, cách chụp evidence, soạn email xin gia hạn); nối lại bảng bị đứt bởi dòng trống; chuyển dòng v0.8 từ bảng tuần 4 về tuần 1; sửa dòng luật 9 cho khớp cách ghi mới | SV1 tự điền | |
| 11/12/2026 | Claude Code (VS Code) | `Tổng hợp cho tôi nội dung báo cáo tuần 1 để tôi nộp` | Soạn nội dung báo cáo Tuần 1 nộp portal từ repo: bảng việc đã làm theo task, danh sách evidence, giờ làm, khai báo AI, danh sách phần chưa xong; không tạo file mới, chỉ thêm dòng log này | SV1 tự điền | |

Còn một phiên tạo `config/query-config.json` và `config/check_query_config.py` chưa có prompt nguyên văn trong file này. SV1 dán lại từ chat trước khi nộp.

### Đoạn góp ý dán ngày 11/12 (nguyên văn)

Mình thấy các điểm sau cần làm rõ:
1. CORS phải cấu hình riêng cho S3 upload bucket. Web PUT trực tiếp bằng presigned URL nên cấu hình CORS của API Gateway không áp dụng cho request này. Bucket tài liệu cần cho phép đúng origin của web và method PUT, cùng các header upload cần dùng. AWS: S3 CORS rules. Presigned PUT cũng yêu cầu Content-Type khi upload khớp với giá trị đã ký. AWS: Upload with presigned URLs
2. Mã lỗi 413 đang gắn nhầm với API Gateway. File đi thẳng lên S3, không qua API Gateway, nên giới hạn payload API Gateway không kiểm soát file upload đó. POST /analyze nên kiểm tra object đã tồn tại và xác nhận kích thước/loại file trước khi gọi Textract; quy định giới hạn file cần gắn với chính luồng upload. Presigned URL còn dùng được đến khi hết hạn và có thể ghi đè cùng key, nên cần quyết định cách xử lý nếu file bị upload lại sau khi đã analyze. AWS: Presigned URLs
3. Response 202 cần một cơ chế thực sự chạy job nền. Contract nói API khởi chạy Textract async rồi web poll GET, còn kiến trúc có Lambda poller; nhưng sơ đồ chưa thể hiện ai gọi poller. Phải chốt bước khởi chạy poller và lưu trạng thái/job ID thành công trước khi trả 202; nếu không, document có thể mắc ở ANALYZING.
4. Chốt HTTP status cho nhánh sync. Hiện /analyze trả 202 nhưng đôi lúc đã có DONE và fields. Nên thống nhất: sync trả kết quả hoàn tất với 200, async trả 202; hoặc giữ một quy ước khác nhưng để web biết rõ khi nào phải poll. Tương tự, GET trả 200 với trạng thái FAILED đã hợp lý; bảng lỗi nên nói rõ 500 TEXTRACT_FAILED dành cho lỗi xảy ra ngay trong request, không phải job đã hoàn tất thất bại.
5. Sửa mô tả "5 bước/endpoint". Bảng có 5 route API, nhưng GET /documents và /raw được đánh dấu tùy chọn, còn PUT upload là request tới S3 chứ không phải endpoint API Gateway. Nên gọi đúng phần bắt buộc và phần tùy chọn để SV2 không mất thời gian dựng route chưa cần.
Kế hoạch mock cũng hợp lý nếu hiểu là mỗi người triển khai bản tương ứng trong account của mình: SV2 làm web với mock trong account riêng; sau đó pull/nhận Lambda thật từ repo và triển khai vào account đó để tích hợp. web/config.js nên có file mẫu được commit, còn file chứa base URL riêng thì không commit.

### Đoạn góp ý vòng 2 dán ngày 11/12 (nguyên văn)

Chọn sync hay async dựa trên điều gì? Contract nói documentType quyết định mode ngay từ POST /documents, nhưng cũng nói tài liệu nhiều trang luôn phải async. Nếu cùng một loại giấy tờ có cả bản một trang lẫn nhiều trang, server chưa biết số trang trước khi file được tải lên. Hoặc quy định rõ mỗi documentType chỉ có một dạng trang trong bộ demo và validate, hoặc xác định mode sau khi upload dựa trên tài liệu; khi đó không nên trả mode như thông tin chắc chắn từ POST /documents.

Thời gian poll không khớp số lần thử. “Nghỉ 2 giây, tối đa 40 lần” tương đương khoảng 80 giây cộng thời gian gọi API, không phải 10 phút. Chốt một giới hạn duy nhất; nếu muốn đợi gần 10 phút thì số lần thử phải phản ánh thời gian đó, đồng thời vẫn nằm trong timeout Lambda.

Tránh chạy nhiều poller trùng nhau. GET /documents/{docId} có thể gọi poller lại khi bản ghi ANALYZING đã cũ hơn 60 giây. Nếu web poll liên tục hoặc hai người cùng mở, nhiều GET có thể tạo nhiều poller cho một JobId. Cần một khóa/lease có cập nhật điều kiện trong DynamoDB để chỉ cho phép một poller chạy tại một thời điểm.

Sơ đồ chưa khớp contract: contract nói Lambda API gọi Lambda poller bất đồng bộ, nhưng [architecture-v1.md](D:/UTE/CLO/Final_Project/docs/architecture/architecture-v1.md) chưa thể hiện mũi tên gọi này. Cũng cần xác minh LabRole được phép gọi Lambda poller (lambda:InvokeFunction) trong từng account.

Trạng thái khi gọi poller lỗi: API đã ghi ANALYZING và JobId rồi mới thử invoke; nếu invoke thất bại, API trả 500 nhưng document vẫn ANALYZING, còn lần gọi analyze tiếp theo bị 409. Cơ chế GET tự khởi động lại có thể cứu tình huống này, nhưng nên xác định rõ lúc nào được retry và dùng cùng khóa/lease để không tạo poller trùng.

### Đoạn góp ý vòng 3 dán ngày 11/12 (nguyên văn)

Chưa nên coi API contract là bản chốt để viết backend, vì còn ba điểm cần xử lý:
1. Query config được contract dựa vào nhưng không có trong checkout hiện tại. Contract tham chiếu config/query-config.json, nhưng file không tồn tại ở đường dẫn đó trong repo đang mở. Trong khi [TASKS.md (line 45)](D:/UTE/CLO/Final_Project/docs/TASKS.md:45) và PROJECT-NOTES ghi config đã có. Cần đưa config vào nhánh chung hoặc sửa tài liệu theo đúng nhánh chứa nó; nếu không, SV1 và SV2 chưa có một nguồn chung để chốt documentType, alias và mode.
2. Cơ chế “nhánh sync gặp PDF nhiều trang thì tự chuyển async” chưa đủ chắc. Textract đồng bộ hỗ trợ PDF một trang; xử lý PDF nhiều trang cần API bất đồng bộ. Tài liệu AWS nêu rõ giới hạn một trang cho PDF/TIFF ở nhánh sync, nhưng không bảo đảm lỗi trả về sẽ luôn nhận diện được chính xác là “tài liệu nhiều trang” để chuyển nhánh. Tài liệu xử lý đồng bộ, giới hạn định dạng và số trang. Nên chốt một trong hai cách: giới hạn/kiểm tra trang trước khi gọi Textract, hoặc quy định loại file có số trang không chắc chắn dùng async. Cũng ghi rõ web phải dựa vào HTTP 200/`202` sau khi gọi analyze để quyết định có poll; mode ở bước tạo chỉ là dự kiến.
3. Vẫn có đường khiến trạng thái kẹt ANALYZING. Mục 121 nói lỗi ở bước 4/5 sẽ đặt FAILED, nhưng chỉ đúng nếu Lambda bắt được lỗi và còn chạy để ghi trạng thái. Nếu Lambda bị timeout hoặc dừng giữa lúc đã ghi ANALYZING và lúc lưu kết quả/`jobId`, tài liệu có thể kẹt. Cần định nghĩa cách phục hồi khi ANALYZING quá hạn mà thiếu jobId, hoặc khi lời gọi xử lý bị ngắt giữa chừng.

### Đoạn góp ý vòng 4 dán ngày 11/12 (nguyên văn)

mình chưa xem là đã chốt hoàn toàn để hai bên cùng code trên main.
- Chia sync/async: Hợp lý hơn: PNG/JPEG dùng sync, PDF dùng async, và web dựa vào mã HTTP của /analyze. Tuy nhiên, contract còn ghi TIFF đi async ở [mục phân nhánh (line 20)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:20), trong khi bảng lỗi chỉ chấp nhận PDF, PNG, JPEG ở [mục mã lỗi (line 263)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:263). Hãy thêm TIFF vào danh sách định dạng được nhận, hoặc bỏ TIFF khỏi luồng hỗ trợ. AWS có hỗ trợ TIFF cho xử lý async, nhưng hệ thống cần nhất quán từ upload đến validate. Giới hạn định dạng Textract
- Phục hồi khi thiếu jobId: Có cơ chế đánh dấu INTERRUPTED sau 15 phút, đây là bổ sung tốt. Nhưng mô tả hiện gắn trường hợp này riêng với Lambda chết lúc tạo job ở [mục phục hồi (line 141)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:141); nhánh sync cũng có thể bị dừng sau khi chuyển trạng thái sang ANALYZING mà chưa lưu kết quả. Nên mô tả đây là phục hồi chung cho lượt analyze bị ngắt khi item còn ANALYZING và chưa có jobId. Ngoài ra, câu “hạn chót chỉ có một” ở dòng 151 giờ không còn đúng vì tài liệu có cả mốc phục hồi 15 phút lẫn timeout job 30 phút.
- Query config: Contract đã nói rõ config nằm ở nhánh sv1/query-config, nhưng nhánh đó chưa merge vào main và file config trên nhánh đó vẫn còn các trường mode cũ. Chính contract ghi cần xóa chúng khi merge ở [dòng 14 và 23 (line 14)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:14). Vậy điểm này đã được ghi nhận, nhưng chưa hoàn tất tích hợp; người làm web trên main hiện chưa có config chung để đối chiếu.
Kết luận: Có thể tiếp tục làm web mock và backend trên nhánh phù hợp. Trước khi coi hợp đồng đã chốt giữa hai người, hãy thống nhất danh sách định dạng (đặc biệt TIFF), làm rõ cách phục hồi cho cả sync lẫn async, rồi merge config đã bỏ mode vào main.

### Đoạn góp ý vòng 5 dán ngày 11/12 (nguyên văn)

Mình còn thấy bốn việc cần chốt:
1. Query config chưa vào main. Checkout hiện tại vẫn không có config/; file chỉ có trên sv1/query-config, và config ở nhánh đó vẫn còn các trường mode. [Contract (line 14)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:14) đã ghi rõ tình trạng này, nên đây là phụ thuộc tích hợp đã biết chứ chưa được giải quyết. Trước khi SV2 code dựa vào documentType/alias chung, cần merge config và bỏ các trường mode cũ.
2. Mã lỗi sync chưa nhất quán. [Bước analyze (line 124)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:124) ghi lỗi ở nhánh sync trả 500 INTERNAL, nhưng [bảng lỗi (line 278)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:278) và phần giải thích ngay sau đó quy định Textract sync lỗi trả 500 TEXTRACT_FAILED. Chọn một mã và dùng thống nhất.
3. Sơ đồ kiến trúc còn ghi quyết định timeout cũ. Contract đã nêu hai mốc 15 và 30 phút, nhưng [architecture-v1.md (line 62)](D:/UTE/CLO/Final_Project/docs/architecture/architecture-v1.md:62) vẫn ghi “hạn chót duy nhất là 30 phút”. Cập nhật dòng đó để tài liệu kiến trúc không mâu thuẫn với contract.
4. Không thể đảm bảo FAILED đã được ghi khi chính DynamoDB lỗi. Bảng lỗi nói lỗi DynamoDB trả 500 INTERNAL nhưng item đã được đặt FAILED và có thể chạy lại. Nếu lần ghi DynamoDB thất bại, trạng thái đó không được đảm bảo. Nên giới hạn cam kết FAILED cho trường hợp Textract lỗi và lần ghi trạng thái thất bại thành công; mô tả riêng trường hợp DynamoDB không ghi được.

### Đoạn góp ý vòng 6 dán ngày 11/12 (nguyên văn)

Khi chạy lại tài liệu cũ, bước chuyển sang ANALYZING chưa xóa kết quả cũ. [UpdateItem ở bước 3 (line 112)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:112) chỉ nêu xóa jobId và lockUntil, nhưng contract yêu cầu fields phải là null khi đang chạy. Nếu chạy lại từ DONE hoặc FAILED, fields/`error` cũ có thể còn trong item. Điều này còn làm hỏng phục hồi: [GET chỉ đánh dấu `INTERRUPTED` khi thiếu cả kết quả lẫn `jobId` (line 149)](D:/UTE/CLO/Final_Project/docs/architecture/api-contract.md:149). Hãy ghi rõ khi bắt đầu lần chạy mới phải xóa các thuộc tính kết quả/lỗi cũ như fields, error và pageCount.

### Phần SV1 tự làm, bước nào phải vào AWS Lab

Vào Lab là thao tác trên AWS Academy Learner Lab, không làm được ở máy local: Start Lab, chờ biểu tượng AWS chuyển xanh, mở AWS Details lấy credentials, cập nhật `~/.aws/credentials` nếu dùng CLI, mở AWS console ở region `us-east-1`, làm việc, chụp evidence có Account ID / Region / giờ, rồi End Lab. Nếu chỉ cần chạy lệnh CLI hoặc Python thì mở CloudShell trong console, credential và boto3 có sẵn, khỏi dán key. Chi tiết Readme của Lab lưu ở `docs/reference/learner-lab-readme.md`.

| Việc của SV1 | Làm ở đâu | Đã xong chưa |
|---|---|---|
| Chốt Project No với giảng viên | Ngoài Lab (chat/portal) | Chưa |
| Kiểm tra trust policy của `LabRole` có `textract.amazonaws.com` | **Lab**: IAM → Roles → `LabRole` → Trust relationships | Xong 11/12: không có Textract, chốt phương án B |
| Ghi nhận VPC mặc định và danh sách subnet | **Lab**: VPC console, `us-east-1` | Xong: `vpc-0cd799900ef814a6f`, 6 subnet |
| Tạo bucket tài liệu, Block all public access, tag `Project`/`Owner` | **Lab**: S3 | Xong: `idp-docs-382009256711` |
| Tạo bucket web tĩnh | **Lab**: S3 | Xong: `idp-web-382009256711` |
| Chụp evidence vào `evidence/w1/sv1/` | Chụp trong **Lab**, lưu file ở máy local | Xong 11/12: `01a`–`01d`, `02`, `03`, `04` |
| Vẽ diagram PNG bằng draw.io, icon AWS | Local | Chưa |
| Điền cột "Đã sửa gì" trong bảng log phía trên | Local | Liên tục |

Thứ tự làm trong Lab: LabRole → VPC mặc định → bucket tài liệu → bucket web, chụp ảnh ngay sau mỗi bước. Kết quả bước LabRole đã chốt: không có `textract.amazonaws.com`, nên sơ đồ bỏ SNS/SQS, vẽ bản icon AWS theo phương án B.

## Tuần 2 (11/12 - 18/12)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| 11/12/2026 | Claude Code (VS Code) | `Note thêm trong timeline là 15h là hết hạn` | Thêm 1 dòng vào mục Timeline `docs/PROJECT-NOTES.md`: hạn nộp mỗi mốc là 15:00, không phải hết ngày. | SV1 tự điền | |
| 17/12/2026 | Claude Code (VS Code) | `Note lại form nộp báo cáo này để mỗi tuần dùng:` kèm nguyên văn báo cáo tuần 1 SV1 đã nộp | Tạo `docs/templates/weekly-report.md`: khung báo cáo tuần theo đúng 6 mục của bản tuần 1 (mục tiêu, việc đã hoàn thành, bằng chứng, giờ làm, khai báo AI, kế hoạch tuần sau) cộng khối AI hỗ trợ tách theo công cụ; thêm 1 dòng trỏ tới file này ở mục 4 `docs/PROJECT-NOTES.md`. | SV1 tự điền | |
| 17/12/2026 | Claude Code (VS Code) | `pull về` | `git pull --ff-only` kéo 2 commit của SV2 (`930ba4f`, `1ac4f67`): thêm `src/web/` (mock frontend, API client), 27 ảnh evidence tuần 2, đổi tên 6 ảnh evidence tuần 1, xoá `SV2-DECISIONS.md` ở gốc, cập nhật `docs/ai-log/sv2.md`; không đụng file SV1 đang sửa nên không xung đột | SV1 tự điền | |
| 17/12/2026 | Claude Code (VS Code) | `commit và push trước đi` | Commit `docs/PROJECT-NOTES.md`, `docs/ai-log/sv1.md`, `docs/templates/weekly-report.md` và push `main` lên `origin` | SV1 tự điền | |

## Tuần 3 (18/12 - 25/12)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| | | | | | |

## Tuần 4 (25/12 - 01/01)

| Ngày | Công cụ / model | Prompt | Phần AI tạo ra | Đã sửa gì, kiểm tra thế nào | Commit |
|---|---|---|---|---|---|
| | | | | | |
