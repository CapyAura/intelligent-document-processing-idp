# Chia việc

SV1 và SV2 là chỗ giữ tên, đổi thành tên thật một lần rồi thôi. Mỗi người tối thiểu 8 giờ mỗi tuần, cột giờ dưới đây chỉ là ước lượng, giờ thật ghi vào worklog.

Quy tắc để không conflict: mỗi bảng dưới đây thuộc về một người. Không sửa bảng của người kia. Cần đổi việc của nhau thì nhắn rồi để người đó tự sửa.

Bảng phân quyền file đầy đủ ở [ONBOARDING.md](ONBOARDING.md).

## Cách đọc căn cứ

Mỗi task có cột **Căn cứ gốc**. Mã `B` trỏ tới trích đoạn brief đề tài do nhóm cung cấp; mã `G` trỏ tới đúng section/tuần/tiêu chí trong rubric Word của môn. Các mã mở được trích đoạn hoặc locator trong [PROJECT-BRIEF.md](reference/PROJECT-BRIEF.md). `D` nghĩa là chi tiết triển khai nhóm tự chọn để làm rõ/đáp ứng yêu cầu, không phải câu bắt buộc trong đề. Nếu task chỉ có `D`, đó là khuyến nghị kỹ thuật, có thể đổi sau khi xác minh quyền AWS.

| Mã nguồn | Nơi trích |
|---|---|
| [B1](reference/PROJECT-BRIEF.md#b1-products) | Brief: tên đề tài và 5 sản phẩm Phase 1 |
| [B2](reference/PROJECT-BRIEF.md#b2-services) | Brief: 5 dịch vụ bắt buộc; chỉ dùng tài liệu mô phỏng |
| [B3](reference/PROJECT-BRIEF.md#b3-phases) | Brief: Phase 1 trong 4 tuần; Phase 2/3; nghiên cứu cần câu hỏi, phương pháp, phép đo trên AWS và so sánh |
| [B4](reference/PROJECT-BRIEF.md#b4-week-plan) | Brief: kế hoạch công việc theo tuần 1–4 |
| [B5](reference/PROJECT-BRIEF.md#b5-rules) | Brief: giờ làm, AWS Lab, AI, tags, cleanup, evidence và video |
| [G21](reference/PROJECT-BRIEF.md#g21)–[G23](reference/PROJECT-BRIEF.md#g23) | Guide §2.1–2.3: nhóm/giờ, AI, giới hạn AWS |
| [G31](reference/PROJECT-BRIEF.md#g31)–[G34](reference/PROJECT-BRIEF.md#g34) | Guide §3: checkpoint từng tuần |
| [G41](reference/PROJECT-BRIEF.md#g41)–[G48](reference/PROJECT-BRIEF.md#g48) | Guide §4: 8 mục bàn giao |
| [G4R](reference/PROJECT-BRIEF.md#g4r) | Guide §4: cấu trúc báo cáo khuyến nghị |
| [G51](reference/PROJECT-BRIEF.md#g51)–[G59](reference/PROJECT-BRIEF.md#g59) | Guide §5: rubric 9 tiêu chí |
| [G6](reference/PROJECT-BRIEF.md#g6), [G7](reference/PROJECT-BRIEF.md#g7) | Guide §6 vấn đáp và §7 checklist |
| [D](reference/PROJECT-BRIEF.md#quy-tắc-diễn-giải) | Chi tiết thiết kế do nhóm chọn, không phải yêu cầu nguyên văn |

## Điều kiện áp dụng mọi tuần

- Trước khi tạo tài nguyên, xác nhận region thuộc `us-east-1`/`us-west-2`, dùng LabRole có sẵn, không tạo IAM user/group/role, tôn trọng quota Learner Lab (đặc biệt Lambda concurrency ≤10), và gắn tag `Project`/`Owner` cho resource hỗ trợ tag. Nếu Project No chưa được cấp thì chốt với giảng viên trước khi tạo tài nguyên cần tag. [B5], [G23], [D]
- Cuối mỗi phiên AWS, stop/delete tài nguyên theo yêu cầu Lab; giữ code, mẫu và evidence trong Git/local để dựng lại. Ghi rõ tài nguyên nào chưa thể dọn và lý do. [B5], [G23], [G56]
- Evidence nộp ở mọi tuần phải là output thật từ AWS, có Account ID, Region và ngày giờ; không crop/chỉnh screenshot. [B5], [G44]

## Tuần 1 (04/12 - 11/12): khảo sát, kiến trúc, nền

### SV1, 9.5 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Đọc docs Textract Queries/AnalyzeDocument, kiểm tra ngôn ngữ và giới hạn query; ghi nguồn vào `docs/textract-notes.md` | 2 | [B1], [D] | Đã chốt tiếng Anh: bộ mẫu sinh lại bằng tiếng Anh, ngôn ngữ duy nhất nằm trong cả nhóm hỗ trợ Queries và FORMS; cổng ngôn ngữ đã qua |
| Vẽ kiến trúc v1, export PNG; quyết định có cần VPC riêng không | 2 | [B4], [G31], [G42], [G51], [D] | Ghi lý do chọn/không chọn VPC theo kiến trúc serverless và quyền/chi phí Lab; không tạo VPC/NAT chỉ vì đó là ví dụ trong kế hoạch |
| Kiểm tra quyền LabRole và khả năng dùng SNS/SQS cho Textract async | 0.5 | [B5], [G23], [D] | Ghi quyền có thật và quyết định luồng; SNS/SQS là phương án kỹ thuật, không phải dịch vụ bắt buộc trong brief |
| Sau khi chốt Project No, tạo bucket S3 tài liệu và gắn tag `Project`/`Owner`; kiểm tra truy cập | 1.5 | [B2], [B5], [G23], [G31], [G54] | Bucket có tags đúng; tài liệu không public. Block Public Access/versioning là lựa chọn bảo mật/khôi phục của nhóm [D] |
| Sinh/chuẩn hóa bộ ≥30 biểu mẫu mô phỏng, có hợp đồng/đơn từ và ground truth | 2 | [B1], [B2], [D] | Đã sinh lại 30 tài liệu tiếng Anh (21 PDF, 9 JPG); CSV có 319 dòng dữ liệu + header, field là slug tiếng Anh; điều kiện benchmark đã đạt |
| Viết query config JSON theo loại giấy tờ, có câu hỏi và alias | 1.5 | [B1], [D] | Đã có `config/query-config.json` cho 9 loại giấy tờ, đã merge vào `main` (merge commit `b44ac21`) và bỏ trường `mode` vì nhánh xử lý được xác định từ `contentType`; `config/check_query_config.py` chạy sạch. Còn đối chiếu alias với block `QUERY` thật sau lần chạy thử |

### SV2, 9.5 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Xác nhận remote Git, ghi tên nhóm và Project No; chuẩn hóa tag `Project`/`Owner` | 1 | [B5], [G23], [G31], [G43], [G53] | Remote `origin` đã cấu hình; README có ID dự án; commit history của cả hai cần có đóng góp. Nếu Project No chưa cấp, hỏi giảng viên trước khi tạo tài nguyên cần tag |
| Làm preflight Learner Lab: region, LabRole, quota, chi phí, không tạo IAM role | 0.5 | [B5], [G23], [D] | Ghi account/region và quota trước khi tạo; không vượt Lambda concurrency 10 hay giới hạn Lab khác |
| Tạo DynamoDB table; chọn `docId` làm partition key; gắn tag và ghi thử item | 2 | [B1], [B2], [B5], [G23], [G32] | Đọc lại item bằng CLI, có tags đúng; chốt schema nội bộ theo [hợp đồng API](architecture/api-contract.md), gồm các thuộc tính cần cho `jobId`, `lockUntil`, `analyzeStartedAt`, `etag`, trạng thái và kết quả; `docId` là schema do nhóm chọn [D] |
| Tạo Lambda khung, dùng LabRole hiện có và gắn tag | 1.5 | [B1], [B2], [B5], [G23], [G32] | Function chạy được; không tạo IAM role mới. In biến môi trường chỉ là smoke check [D] |
| Gọi thử AnalyzeDocument với Queries trên 2–3 mẫu ngôn ngữ đã xác nhận, lưu response nhỏ phục vụ parser | 3 | [B1], [G32], [D] | Chỉ chạy sau khi chốt language support; response cho thấy `QUERY`/`QUERY_RESULT`; số 2–3 và lưu response là phương pháp thử do nhóm chọn |
| Ghi worklog tuần 1 | 1.5 | [B5], [G21], [G31], [G46] | Worklog đúng người, giờ thực tế ≥8 giờ/người trong tuần, có evidence |

Chỉ task chạy thử Textract cần file mẫu của SV1. Tự viết 3 câu hỏi query ngay trong lần gọi thử, không chờ `config/query-config.json`. Ba task còn lại làm song song được.

## Tuần 2 (11/12 - 18/12): chức năng chính chạy được

### SV1, 10 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Chọn và triển khai luồng xử lý Textract cho định dạng mẫu theo [hợp đồng API](architecture/api-contract.md) | 3 | [B1], [G32], [D] | PNG/JPEG đi `AnalyzeDocument` đồng bộ; PDF đi `StartDocumentAnalysis` bất đồng bộ và lấy đủ trang qua `GetDocumentAnalysis`; xử lý đúng mã 200/202 và cập nhật trạng thái theo contract. Đây là lựa chọn kỹ thuật theo bộ mẫu [D] |
| Viết parser cho `QUERY`/`QUERY_RESULT`, có nhánh không tìm thấy | 2.5 | [B1], [G52], [D] | Có test parser trên response đã lưu; unit test là phương pháp kiểm tra nhóm chọn |
| Ghi kết quả trích xuất/confidence vào DynamoDB và lưu response thô nếu cần | 1.5 | [B1], [B2], [G52], [D] | UI đọc được trường và confidence; schema/prefix `raw/` là thiết kế; tuân giới hạn item |
| Xử lý lỗi đầu vào, job thất bại và tài liệu ngoài giới hạn hỗ trợ theo [hợp đồng API](architecture/api-contract.md) | 1.5 | [B1], [G52], [D] | Trả đúng envelope/mã lỗi; ghi `FAILED` với mã `TEXTRACT_TIMEOUT` hoặc `INTERRUPTED` khi phù hợp; chạy lại từ `DONE`/`FAILED` phải xóa kết quả cũ; không để item kẹt ở `ANALYZING` sau lỗi có thể phục hồi |
| Kiểm thử trên 3 tài liệu đại diện, gồm mẫu nhiều trang nếu pipeline chọn hỗ trợ | 1.5 | [B4], [G32], [G55], [D] | Lưu kết quả/evidence; cỡ mẫu 3 là smoke test, không thay thế đánh giá trên bộ ≥30 |

### SV2, 10 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Tạo API Gateway cho các route bắt buộc theo [hợp đồng API](architecture/api-contract.md) | 2.5 | [B1], [B2], [G32], [D] | `POST /documents`, `POST /documents/{docId}/analyze` và `GET /documents/{docId}` gọi được; upload file là browser `PUT` trực tiếp lên S3 bằng presigned URL, không gửi file qua API Gateway. List/raw là route tùy chọn, làm sau luồng chính [D] |
| Nối API Gateway với Lambda; cấu hình và kiểm tra CORS API Gateway lẫn bucket S3 | 1.5 | [B2], [G32], [D] | `OPTIONS`/CORS của API hoạt động và browser dùng được bucket qua presigned URL (`PUT` để upload; `GET` nếu giao diện đọc raw trực tiếp); kiểm tra bằng trình duyệt. Hai cấu hình CORS là hai phần riêng [D] |
| Làm giao diện theo luồng trong [hợp đồng API](architecture/api-contract.md): khởi tạo, PUT S3, analyze, xem trạng thái/kết quả | 4 | [B1], [G52], [D] | UI dùng mã 200/202 để quyết định đọc kết quả hay poll `GET`; hiển thị confidence và phân biệt không tìm thấy với confidence thấp. S3 static hosting và presigned URL là phương án triển khai [D] |
| Phân biệt trực quan confidence thấp với query không có kết quả | 1 | [B1], [G52], [D] | Người xem nhận ra hai trạng thái; không xây workflow phê duyệt Phase 3 trong Phase 1 |
| Ghi worklog tuần 2 | 1 | [B5], [G21], [G32], [G46] | Worklog đúng người và giờ thực tế ≥8 giờ/người trong tuần |

## Tuần 3 (18/12 - 25/12): tích hợp, bảo mật, monitoring, IaC

### SV1, 9 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Viết IaC để dựng lại hệ thống (CloudFormation/SAM là lựa chọn) | 4 | [B3], [B4], [G33], [G53], [D] | Có thể tạo lại stack từ đầu; tên framework là quyết định nhóm chọn |
| Đưa tag `Project` và `Owner` vào tài nguyên/template nếu dịch vụ hỗ trợ | 1 | [B5], [G23], [G56] | Kiểm tra được tag ở tài nguyên; không giả định mọi loại resource hỗ trợ tagging giống nhau [D] |
| Hoàn thiện README với điều kiện, deploy, cleanup và kiểm tra | 2 | [G43], [G53] | Người khác theo hướng dẫn dựng/xóa được hệ thống |
| Tự động hóa cleanup theo stack hoặc quy trình documented | 1 | [B5], [G33], [G48], [G56], [D] | Có bằng chứng tài nguyên đã dọn; dùng script hay lệnh IaC tùy stack |
| Rà quyền LabRole, least privilege, encryption/secrets và quyền thực tế | 1 | [B5], [G23], [G54], [G6] | Nêu cấu hình mã hóa phù hợp; xác nhận không hard-code credential. Nếu không cần Secrets Manager/Parameter Store thì ghi rõ không có secret ứng dụng cần lưu |

### SV2, 9 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Tạo CloudWatch dashboard cho số invocation, error, duration | 2 | [B4], [G33], [G55] | Dashboard/metrics có bằng chứng với thời gian và region |
| Cấu hình alarm cho Errors/Duration và kiểm tra hành vi | 2 | [G55], [D] | Alarm và ngưỡng do nhóm chọn được kiểm tra; rubric yêu cầu monitoring nhưng không quy định ngưỡng cụ thể |
| Ghi log đủ để truy vết một tài liệu qua các bước | 1.5 | [G33], [G55], [D] | Có thể tra cứu theo `docId`; cấu trúc log cụ thể là quyết định nhóm |
| Rà quyền truy cập S3, encryption at rest/in transit, secrets, thời hạn URL và ingress nếu có | 2 | [B5], [G23], [G33], [G54], [D] | Có evidence về least privilege/mã hóa và không lộ credentials. Private bucket/URL 5 phút/no-ingress là profile nhóm chọn, không phải nguyên văn brief |
| Thu thập evidence tuần 3 | 1.5 | [B5], [G33], [G44] | Screenshot/CLI output hiện Account ID, Region, thời gian; không crop/chỉnh |

## Tuần 4 (25/12 - 01/01): test, so sánh, chi phí, dọn dẹp, báo cáo

### SV1, 10 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Rà ground truth ≥30 mẫu; chốt research question và protocol trước khi đo | 2 | [B1], [B3], [G55], [D] | Định nghĩa câu hỏi, cách chọn mẫu/đo Queries so với FORMS, metric và cách tính trước khi chạy benchmark; mỗi trường có đáp án chuẩn |
| Đo Queries theo ground truth: coverage/độ đúng/confidence, latency và tải thử nhỏ | 1.5 | [B1], [B3], [G55], [D] | Có phép đo tái lập trên AWS; ghi rõ metric/công thức, tải thử không vượt quota Lab và kịch bản lỗi; phân tích kết quả |
| Chạy AnalyzeDocument FORMS trên cùng dữ liệu để so sánh | 1.5 | [B1], [B3], [G55], [D] | Bảng Queries/FORMS trên cùng mẫu/ground truth; so sánh accuracy/coverage, confidence và latency với công thức rõ |
| Hoàn thiện báo cáo kết quả, phương pháp, biểu đồ và phần triển khai/kiểm thử | 4 | [B3], [B4], [G34], [G41], [G57] | Số liệu khớp CSV; final report có đủ các phần được liệt kê ở task tổng kết cuối kỳ |
| Viết lỗi gặp và bài học dựa trên worklog thật | 1 | [G34], [G57], [G6] | Mô tả lỗi và cách xử lý có thể giải thích; không đặt chỉ tiêu “3 lỗi” nếu nhóm không gặp đủ lỗi thật |

### SV2, 10 giờ

| Task | Giờ | Căn cứ gốc | Xong khi |
|---|---:|---|---|
| Cost Explorer: tổng hợp theo service/tag và khoảng thời gian | 1.5 | [B5], [B4], [G34], [G48], [G56] | Ảnh/chi phí lọc theo service và tag kèm kỳ báo cáo |
| Tính chi phí mỗi tài liệu và nêu phương án tối ưu | 1.5 | [B3], [B4], [G48], [G56], [D] | Có số thực tế/ước tính, nêu giả định; cost mỗi tài liệu là phân tích nhóm chọn |
| Viết phần bảo mật và chi phí của báo cáo | 2.5 | [G34], [G48], [G54], [G56], [G57] | Nội dung khớp cấu hình và evidence thật |
| Dọn dẹp tài nguyên sau phiên/cuối dự án và lưu bằng chứng | 1.5 | [B5], [B4], [G34], [G48], [G56] | Có chứng cứ cleanup; không ghi “không còn chi phí” nếu còn lưu trữ/chi phí chưa kết toán |
| Viết kịch bản và quay demo hệ thống live, ≤10 phút, cả hai tham gia | 3 | [B5], [G45], [G58] | Demo sản phẩm chính; dashboard là nội dung minh họa thêm [D] |

## Cuối kỳ, cả hai

| Task | Căn cứ gốc | Xong khi |
|---|---|---|
| Rà checklist nộp bài gốc và danh sách trong PROJECT-NOTES.md | [G7] | Đối chiếu đủ từng mục, ghi rõ mục chưa làm |
| Hoàn thiện 4 worklog và AI usage declaration theo từng sinh viên | [B5], [G21], [G22], [G46], [G47] | Form có giờ/đóng góp và khai AI đúng thực tế; không để trống hoặc ghi thay nhau |
| Ráp báo cáo PDF/DOCX 15–30 trang và soát nội dung/evidence | [G41], [G57], [G6] | Báo cáo tự viết, nhất quán với hệ thống và có phần lỗi/bài học |
| Đảm bảo đủ phần báo cáo: introduction/mục tiêu/phạm vi Phase 1, architecture/lý do chọn, implementation, security, testing & monitoring, cost, problems/lessons, đóng góp nhóm, khai AI, references; nêu Phase 2/3 là hướng phát triển | [B3], [G4R], [G41], [G57] | Đối chiếu đủ cấu trúc khuyến nghị ở guide §4; không làm Phase 2/3 thay cho sản phẩm Phase 1 và không viết thay phần chưa thực hiện |
| Chốt sơ đồ architecture cuối khớp hệ thống đã deploy | [G42], [G51] | Xuất PNG/PDF dùng AWS icons; mọi thay đổi kiến trúc được phản ánh |
| Đóng gói thư mục `P<ProjectNo>_<ID1>_<ID2>` | [G7], [G41]–[G48] | Đủ 8 mục gốc, có file/link Git và evidence tương ứng |

## Phụ thuộc giữa các task

Phần lớn task chạy song song được. Bảng dưới chỉ mô tả phụ thuộc/cách gỡ cho task đã trích căn cứ ở các bảng theo tuần; không tạo yêu cầu sản phẩm mới. Các quyết định như route API, schema, threshold và log format là [D].

### Chốt trước khi tạo tài nguyên đầu tiên

Khuyến nghị chốt một AWS Learner Lab account làm môi trường deploy chung để tài nguyên, log và evidence thống nhất. Đây là lựa chọn vận hành của nhóm, không phải câu chữ bắt buộc trong brief/rubric; nếu dùng hơn một account thì phải làm rõ cách nối quyền/truy cập, evidence và trách nhiệm từng người trước khi tạo tài nguyên.

### Tuần 1

| Task | Chờ gì | Nếu chưa có thì sao |
|---|---|---|
| SV2 chạy thử AnalyzeDocument | 2 đến 3 file mẫu tiếng Anh của SV1 | Đã gỡ: `samples/` có 30 tài liệu tiếng Anh, đúng nhóm ngôn ngữ Queries/FORMS hỗ trợ; SV2 chạy thử được ngay |
| SV1 kiểm tra LabRole và SNS | Không chờ ai, nhưng làm trước khi vẽ kiến trúc v1 | Không biết có dùng SNS được không thì vẽ sai luồng hoàn tất và phải vẽ lại ở tuần 2 |
| SV1 viết `config/query-config.json` | Bản v1 đã có trên nhánh `sv1/query-config`; chờ thống nhất contract trước khi merge vào `main` | Khi merge, bỏ `mode` khỏi config và chạy checker; alias vẫn cần đối chiếu với block `QUERY` thật sau lần chạy thử trước khi parser tuần 2 bám vào |
| SV2 chốt schema DynamoDB (`docId` và các thuộc tính) | [Hợp đồng API](architecture/api-contract.md) và thiết kế item của SV2 | Chốt partition key cùng các thuộc tính nội bộ cần cho trạng thái/job/lease/kết quả; ghi schema vào README để SV1 map API theo cùng một hình dạng |

### Tuần 2, tuần nhiều phụ thuộc nhất

| Task | Chờ gì | Cách gỡ |
|---|---|---|
| SV1 dựng luồng async | Bucket S3 và file PDF nhiều trang của tuần 1, quyết định về LabRole | Đây là đường găng. Hai thứ kia phải xong trong tuần 1, không dời sang tuần 2 |
| SV1 viết parser kèm unit test | Response JSON SV2 lưu ở tuần 1 | Chưa có thì SV1 tự gọi một lần, hoặc test bằng response giả đúng cấu trúc block |
| SV1 ghi kết quả vào DynamoDB | Bảng và schema `docId` của SV2 | Không có bảng thì viết hàm ghi trước, chạy thử bằng bảng tạm |
| SV2 dựng API Gateway và tích hợp Lambda | Handler Lambda của SV1; [hợp đồng API](architecture/api-contract.md) được SV2 rà soát/chốt | Dựng mock theo ba route bắt buộc và đúng response/status của contract; nối handler thật khi SV1 xong. Upload là PUT trực tiếp lên S3 bằng presigned URL |
| SV2 làm giao diện | Cùng [hợp đồng API](architecture/api-contract.md), và presigned URL do server sinh | UI không tự ký URL; sau `/analyze`, dựa vào 200/202 để hiển thị kết quả hoặc poll `GET` |
| SV2 bật CORS | API và bucket S3 đã deploy/có origin giao diện | Cấu hình CORS riêng cho API Gateway và bucket; thử JSON API và upload PUT từ trình duyệt, không chỉ bằng curl |
| SV2 đánh dấu confidence thấp | `lowConfidenceThreshold` trong response API và quy ước null/0 trong contract | Dùng ngưỡng server trả về; phân biệt query không tìm thấy (`value`/`confidence` null) với confidence bằng 0, không hard-code ngưỡng ở UI |
| SV2 đọc log theo `docId` (tuần 3) | Định dạng log do SV1 quyết trong code | Chốt format ngay tuần 2: mỗi dòng có `docId`, bước đang chạy, thời gian |

### Tuần 3

| Task | Chờ gì | Cách gỡ |
|---|---|---|
| SV1 viết template CloudFormation hoặc SAM | Mọi tài nguyên đã tồn tại và chạy đúng | Viết template tăng dần từ giữa tuần 2 cho từng tài nguyên đã có, đừng để cuối tuần 3 viết một lần rồi dò lỗi |
| SV2 dựng dashboard CloudWatch | Lambda của SV1 đã deploy và đang ghi log | Dashboard dựng được trước với Lambda khung có sẵn từ tuần 1 |
| SV2 kiểm tra bảo mật | Luồng presigned URL của SV1 | Kiểm tra sau khi luồng chạy, trước đó chỉ kiểm tra được bucket private |
| SV2 lọc Cost Explorer theo tag (tuần 4) | Tag `Project` và `Owner` gắn từ tài nguyên đầu tiên ở tuần 1 | Gắn tag ngay lúc tạo, không chờ template tuần 3. Tài nguyên tạo sớm mà thiếu tag thì chi phí sẽ không lọc ra được |

### Tuần 4 và thứ tự cuối kỳ

| Task | Chờ gì |
|---|---|
| SV1 đo độ chính xác | Pipeline chạy được, 30 file mẫu tiếng Anh, raw JSON còn trên S3, `ground-truth.csv` đã rà |
| SV1 chạy AnalyzeDocument FORMS để so sánh | Cùng bộ tài liệu và cùng đáp án đúng với lần đo Queries |
| SV1 viết phần Implementation và Testing | Số liệu của chính SV1, cộng số chi phí và bảo mật của SV2 |
| SV2 viết phần bảo mật và chi phí | Ảnh evidence của tuần 3 |

Thứ tự cứng cuối kỳ: đo độ chính xác lần cuối, chụp Cost Explorer, quay video demo, rồi mới dọn dẹp. Dọn trước khi quay là mất bằng chứng, quay trước khi đo là phải quay lại.

### Không phụ thuộc, làm lúc nào cũng được

Viết worklog, ghi AI log, thu thập evidence, viết README, script cleanup, ghi chú Textract, đọc docs. Hai người không cần chờ nhau cho mấy việc này, làm rải trong tuần để đỡ dồn.
