# Ghi chú dự án CLO: Textract Queries cho giấy tờ hành chính

File này gom lại đề tài, luật của Learner Lab, deadline, form báo cáo tuần và thang điểm. Mục đích là để cả nhóm đọc trước khi làm, tránh mất điểm vì những lỗi không liên quan tới kỹ thuật.

## 1. Đề tài đã chọn

Tên: tự động hoá xử lý giấy tờ hành chính (IDP) bằng Amazon Textract Queries.

Dùng Textract Queries để hỏi thẳng thông tin cần lấy (ngày, số tiền, tên) trên biểu mẫu đã scan, thay vì đọc toàn bộ văn bản rồi tự bóc tách.

Sản phẩm tối thiểu phải nộp (đây là phạm vi Phase 1, đúng 4 tuần):

| # | Sản phẩm | Ghi chú |
|---|---|---|
| 1 | ≥ 30 biểu mẫu mẫu (hợp đồng, đơn từ) | Chỉ dùng tài liệu tự tạo, không dùng giấy tờ thật của người khác |
| 2 | Cấu hình query | Bộ câu hỏi + alias cho từng loại giấy tờ |
| 3 | Lambda xử lý, ghi kết quả vào DynamoDB | Kèm xử lý lỗi và trường hợp không tìm thấy |
| 4 | Giao diện xem kết quả có confidence | Hiển thị được cả trường hợp confidence thấp |
| 5 | So sánh với AnalyzeDocument FORMS | Phải có số liệu, không chỉ nhận xét |

Dịch vụ bắt buộc: Textract, S3, Lambda, DynamoDB, API Gateway.

Phase 2, 3 và phần nghiên cứu ghi trong đề bài (phân loại loại giấy tờ, workflow duyệt khi confidence thấp, đo hiệu quả tự động hoá so với nhập tay) là hướng cho đồ án lớn hơn. Trong 4 tuần này không cần làm, nhưng nên nhắc trong phần "hướng phát triển" của báo cáo để ăn điểm phần kết luận.

## 2. Ràng buộc cứng của AWS Learner Lab

Vi phạm mấy cái dưới đây là mất điểm cả bài, có khi mất luôn account.

| Hạng mục | Luật |
|---|---|
| Region | Chỉ us-east-1 và us-west-2 |
| IAM | Không tạo user/group/role. Dùng LabRole, EC2 dùng LabInstanceProfile. Readme ghi rõ: được tạo service-linked role, và dịch vụ tự tạo role hộ thì thường được, nhưng role thường thì không |
| EC2 | Chỉ loại nano đến large, On-Demand. Tối đa 9 instance chạy và 32 vCPU mỗi Region |
| EBS | ≤ 100 GB, gp2/gp3/sc1/standard, không provisioned IOPS |
| Lambda | Tối đa 10 concurrent executions |
| Ngân sách | Hết credit là account bị disable và mất hết. Kết thúc buổi nào thì stop/delete tài nguyên buổi đó |
| Secrets | Không commit credentials, key, `labsuser.pem` lên Git hay vào báo cáo |

Với đề tài này gần như không cần EC2. Frontend tĩnh để trên S3 là đủ, đỡ tốn credit và không đụng giới hạn instance.

### Chi tiết lấy từ Readme chính thức của Lab

Bản lưu nguyên văn ở [reference/learner-lab-readme.md](reference/learner-lab-readme.md), Readme ghi cập nhật 2025-06-24. Mấy điểm dưới đây khác hoặc bổ sung cho bảng trên:

- Môi trường long-lived. Hết giờ thì session kết thúc nhưng dữ liệu và tài nguyên vẫn còn, mở session sau vẫn thấy. EC2 đang chạy bị stop khi hết session rồi tự start lại ở session sau, nên quên là mất budget; SageMaker notebook thì không tự start.
- Budget hiển thị lấy từ AWS Budgets, cập nhật 8 đến 12 giờ một lần, nên số trên màn hình có thể chậm hơn chi tiêu thật. Vượt budget là account bị disable và tài nguyên bị xoá, không chỉ hết credit.
- Nút Reset đưa account về trạng thái ban đầu, xoá sạch tài nguyên đã tạo, và không hoàn lại budget. Không bấm.
- CloudShell có sẵn AWS CLI, Python 3, boto3 và credential đã cấu hình. Việc chạy thử và thao tác CLI nên làm trong CloudShell thay vì cài CLI ở máy rồi dán key.
- Account đã có sẵn tài nguyên nền: IAM, 2 Lambda function, vài security group và tài nguyên VPC. Đừng nhầm là của nhóm. Dùng Tag Editor, chọn cả `us-east-1` và `us-west-2`, để tìm tài nguyên mình tạo khi dọn dẹp và chụp evidence.
- Dịch vụ của đồ án đều có trong danh sách cho phép: Textract, S3, Lambda, DynamoDB, API Gateway, SNS, SQS, CloudWatch, CloudFormation, Secrets Manager, KMS. CloudFormation, SNS, SQS, DynamoDB, Lambda, API Gateway, Secrets Manager và KMS đều ghi "can assume the LabRole IAM role". Riêng dòng Textract không có ghi chú đó, nên vẫn phải kiểm tra trust policy của LabRole như mục 7.
- Readme xếp NAT Gateway vào nhóm tài nguyên compute đốt budget nhanh nhất, cùng EC2 và RDS. Đây là căn cứ để không dựng VPC riêng kèm NAT.

Credential của lab hết hạn theo từng session. Mỗi lần mở lab phải lấy lại ở AWS Details rồi cập nhật `~/.aws/credentials`, hoặc dùng CloudShell để khỏi phải dán key. Đừng hardcode key vào code, cũng đừng commit file credentials.

## 3. Timeline

| Ngày | Mốc |
|---|---|
| 04/12 | Bắt đầu thực hiện |
| 11/12 | Báo cáo tuần 1 |
| 18/12 | Báo cáo tuần 2 |
| 25/12 | Báo cáo tuần 3 |
| 01/01 | Báo cáo tuần 4 |
| 04/01 | Báo cáo phản biện |
| 12/01 | Báo cáo hội đồng |

Timeline trên portal chỉ ghi ngày/tháng, không ghi năm. Khi điền form thì ghi rõ năm cho chắc.

Hạn nộp mỗi mốc là **15:00** trong ngày ghi ở trên, không phải hết ngày.

Mỗi tuần nộp worklog kèm bằng chứng. Nộp trễ hoặc thiếu tuần nào là mất điểm ở tiêu chí 9 (Process, Teamwork & AI Transparency, 5 điểm), và nếu worklog ghi ít hơn 8 giờ/tuần thì giảng viên có quyền trừ điểm riêng của người đó.

## 4. Form báo cáo tuần phải điền gì

Các trường trên portal:

1. Tuần (chọn 1 đến 4)
2. Tệp đính kèm (không bắt buộc)
3. Nội dung, hỗ trợ Markdown
4. Có dùng LLM/AI không (Có / Không)
5. Nếu Có, khai từng công cụ: công cụ AI, phiên bản/model, prompt đã dùng, nội dung AI tạo ra, phần bạn đã sửa/hoàn thiện

Điểm cần lưu ý: form đòi prompt gốc và phần bạn sửa. Nghĩa là phải ghi lại prompt ngay lúc dùng, không nhớ lại lúc viết báo cáo. Mỗi người mở sẵn file AI log của mình (mục 10) và dán prompt vào đó mỗi lần hỏi AI.

Khai "Không" mà Git history hoặc báo cáo cho thấy có dùng AI thì rơi vào mức "AI declaration vague" của tiêu chí 9.

Khung báo cáo tuần 1 đã nộp, dùng lại mỗi tuần: [docs/templates/weekly-report.md](templates/weekly-report.md).

## 5. Thang điểm 100 và chỗ dễ mất điểm

| Tiêu chí | Điểm | Mức Excellent cần gì |
|---|---|---|
| 1. Architecture & Design | 15 | Diagram khớp đúng hệ thống đã deploy, mọi lựa chọn dịch vụ có lý do, có tính đến giới hạn lab |
| 2. Implementation on AWS | 25 | Toàn bộ sản phẩm chạy thật trên AWS, có bằng chứng từng thành phần, xử lý được lỗi và edge case |
| 3. Automation & Reproducibility | 10 | Dựng lại được từ IaC hoặc script trong Git, README đầy đủ, commit history của cả 2 người |
| 4. Security & Lab Compliance | 10 | LabRole đúng, SG least-privilege, mã hoá, secret trong Secrets Manager/Parameter Store, không vượt giới hạn |
| 5. Testing, Monitoring & Results | 10 | Kịch bản test có số đo, CloudWatch metrics/alarms/dashboard, phân tích kết quả |
| 6. Cost Management & Cleanup | 10 | Resource có tag, Cost Explorer theo service và tag, có tối ưu chi phí, có bằng chứng dọn dẹp |
| 7. Report & Documentation | 10 | Đúng cấu trúc, tự viết, khớp bằng chứng, có phần lỗi gặp và bài học |
| 8. Demo Video | 5 | ≤ 10 phút, hệ thống chạy live trên AWS, cả 2 người nói |
| 9. Process, Teamwork & AI Transparency | 5 | Worklog đủ 4 tuần, mỗi người ≥ 8 giờ/tuần, khai AI đầy đủ |

Ba chỗ nhóm SV hay mất điểm nhất:

- Diagram vẽ lúc đầu rồi deploy thay đổi mà không vẽ lại. Tiêu chí 1 so diagram với hệ thống thật, lệch là tụt mức.
- Làm hết bằng console, không có template hay script. Mất trọn 10 điểm tiêu chí 3 và phần "IaC" của tuần 3.
- Cost Explorer chụp không lọc theo tag Project/Owner, hoặc không có ảnh chứng minh đã stop/delete. Mất điểm tiêu chí 6 dù chi phí rất nhỏ.

Ngoài ra còn buổi vấn đáp cá nhân 15 đến 25 phút, chọn ngẫu nhiên 5 mục trong bài nộp và hỏi bạn đã làm thế nào, tại sao. Không được dùng AI, Internet, tài liệu chuẩn bị sẵn hay hỏi đồng đội. Giảng viên không chấm giải pháp đúng hay sai, chỉ chấm bạn có giải thích được việc mình làm không. Vì vậy phần nào nhờ AI viết thì phải tự đọc lại và sửa cho hiểu.

## 6. Gói nộp

Tên thư mục: `P<ProjectNo>_<StudentID1>_<StudentID2>`, ví dụ `P027_21110001_21110002`.

Trong đó có 8 mục:

1. Báo cáo cuối (PDF/DOCX), 15 đến 30 trang, tự viết
2. Architecture diagram (PNG/PDF), dùng icon AWS, khớp hệ thống đã deploy
3. Source code và template, kèm link Git, README hướng dẫn deploy và cleanup, commit history của cả 2 người
4. Thư mục evidence, screenshot/CLI output từng thành phần, phải thấy Account ID, Region và ngày giờ, không crop, không chỉnh
5. Video demo ≤ 10 phút, cả 2 người xuất hiện hoặc nói
6. 4 worklog tuần
7. Bản khai sử dụng AI
8. Báo cáo chi phí: ảnh Cost Explorer theo service và tag, phân tích ngắn, bằng chứng đã dọn dẹp

Cấu trúc báo cáo được khuyến nghị: giới thiệu, kiến trúc, triển khai, bảo mật, test và monitoring, chi phí, lỗi gặp và bài học, bảng đóng góp nhóm + khai AI, tài liệu tham khảo.

## 7. Bẫy riêng của đề tài này

**Queries nằm trong AnalyzeDocument, không phải DetectDocumentText.** API đồng bộ chỉ nhận bytes và phù hợp với ảnh hoặc PDF một trang. PDF nhiều trang và TIFF phải dùng luồng bất đồng bộ: `StartDocumentAnalysis` rồi `GetDocumentAnalysis`, tài liệu phải nằm trên S3. Bộ 30 biểu mẫu gần như chắc chắn có PDF nhiều trang, nên thiết kế theo luồng async ngay từ đầu thay vì làm sync rồi sửa.

**Kết quả query trả về dạng block.** Mỗi câu hỏi là một block `QUERY` (có text và alias), kết quả nằm ở block `QUERY_RESULT` con với `Text` và `Confidence`. Câu hỏi không khớp gì trên tài liệu thì không có kết quả hoặc confidence bằng 0. Giao diện phải phân biệt được "không tìm thấy" với "tìm thấy nhưng confidence thấp", vì đó chính là đầu vào cho Phase 3.

**Giới hạn số query theo từng trang.** Tài liệu AWS hiện ghi tối đa 15 query/page cho API đồng bộ và 30 query/page cho API bất đồng bộ. Đếm query thực tế trong `config/query-config.json`; nếu vượt giới hạn thì chia batch. Các hạn mức có thể thay đổi, nên xác minh lại trước khi deploy và lưu link nguồn trong ghi chú kỹ thuật.

**Ngôn ngữ bộ mẫu: đã chốt tiếng Anh.** Bảng ngôn ngữ AWS xếp `AnalyzeDocument – Queries` và `StartDocumentAnalysis – Queries` vào nhóm chỉ hỗ trợ tiếng Anh; `FORMS` thuộc nhóm English, Spanish, Italian, Portuguese, French, German. Tiếng Việt không nằm trong danh sách nào, nên gửi bộ mẫu tiếng Việt qua Queries hay FORMS đều không phải phép thử hợp lệ. `samples/make_samples.py` đã sinh lại 30 tài liệu tiếng Anh (21 PDF, 9 JPG), giữ nguyên 319 dòng ground truth, field đổi sang slug tiếng Anh. Nếu sau này giảng viên yêu cầu giữ tiếng Việt thì hỏi hướng dẫn trước; không dùng chi phí AWS để chạy benchmark trên ngôn ngữ ngoài danh sách hỗ trợ.

**Xử lý bất đồng bộ cần chốt luồng hoàn tất.** PDF/TIFF nhiều trang cần `StartDocumentAnalysis` và `GetDocumentAnalysis`; kết quả có thể phân trang qua nhiều lần gọi Get. AWS hướng dẫn nhận thông báo hoàn tất qua SNS (có thể nối SQS hoặc Lambda), và khuyến cáo tránh poll `GetDocumentAnalysis` liên tục vì có thể bị throttle. Không dùng Lambda đang chờ/poll làm thiết kế mặc định. Trước khi chốt kiến trúc, kiểm tra xem LabRole hiện có quyền cần thiết cho SNS/SQS và Textract; chọn cách nhận thông báo phù hợp với quyền có thật. Điều kiện quyết định: `NotificationChannel` bắt buộc có `RoleArn`, là một IAM service role mà `textract.amazonaws.com` được phép assume. Lab không cho tạo role, nên đường SNS chỉ chạy được nếu LabRole có sẵn `textract.amazonaws.com` trong trust policy. Xem ở IAM → Roles → LabRole → Trust relationships. Không có thì chốt phương án gọi `GetDocumentAnalysis` có nghỉ giữa các lần và ghi lý do vào phần kiến trúc; hạn mức Get là 50 TPS ở us-east-1 nên 30 tài liệu chạy tuần tự không bị throttle. Lambda timeout mặc định 3 giây, nhưng tăng timeout không tự giải quyết việc chờ job và retry.

**LabRole cho Lambda.** Không tạo role mới. Chọn LabRole có sẵn khi tạo function. Nếu console không hiện role trong dropdown thì kiểm tra lại Region và ARN của LabRole.

**S3 tài liệu phải private.** Đừng bật public access để hiển thị ảnh. Dùng presigned URL cho giao diện. Bucket frontend tĩnh (nếu có) thì public đọc được, nhưng phải ghi rõ trong phần bảo mật là chỉ bucket đó public và bucket tài liệu thì không.

**DynamoDB item giới hạn 400 KB.** Đừng nhét nguyên response JSON của Textract vào item. Lưu JSON thô vào S3 theo `docId`, DynamoDB chỉ giữ các trường đã trích xuất, confidence và con trỏ tới file S3.

**CORS khi gọi API từ trình duyệt.** Bật CORS trên API Gateway và trả header đúng. Lỗi CORS là lỗi tốn thời gian nhất khi demo.

**Chi phí Textract.** AnalyzeDocument (Forms/Tables/Queries) đắt hơn DetectDocumentText nhiều lần. Khi debug, chạy 1 đến 2 trang mẫu hoặc cache response lại, đừng chạy lại cả 30 tài liệu mỗi lần sửa code. Kiểm tra bảng giá Textract trước khi chạy full bộ, và ghi con số đó vào báo cáo chi phí.

**Phần so sánh với FORMS phải có số.** Chạy cùng bộ tài liệu với `FeatureTypes=["FORMS"]`, so với kết quả Queries theo: số trường lấy được, số trường đúng, confidence trung bình, thời gian xử lý. Chỉ viết "Queries tốt hơn" là mất điểm tiêu chí 5.

**Tài liệu mô phỏng.** Tự soạn hợp đồng, đơn từ giả. Không scan CCCD, sổ đỏ, hợp đồng thật của bất kỳ ai. Vừa là yêu cầu của đề, vừa tránh rắc rối về dữ liệu cá nhân.

## 7.1 Nguồn yêu cầu và cách dùng ghi chú

- Rubric chính thức trong `docs/reference/Student_Project_Guide_and_Rubric.docx` là nguồn chuẩn cho quy định nhóm, số giờ, Learner Lab, checkpoint, gói nộp, chấm điểm và vấn đáp.
- Đề tài/tối thiểu sản phẩm Phase 1 được lấy từ nội dung đề tài giảng viên cung cấp. Phase 2 (phân loại), Phase 3 (duyệt thủ công) và hướng nghiên cứu (đo hiệu quả so với nhập tay) là định hướng mở rộng; không mở rộng phạm vi 4 tuần nếu chưa được yêu cầu.
- Các ghi chú Textract là tài liệu nghiên cứu hỗ trợ triển khai, không thay thế rubric. Xác minh lại giới hạn/API, quyền LabRole và giá AWS ngay trước khi dùng vì thông tin dịch vụ có thể đổi.
- Mốc trong ảnh chỉ có ngày/tháng. Năm ở bảng timeline hiện là suy luận theo học kỳ, cần đối chiếu portal/giảng viên trước khi ghi vào báo cáo. Không tự biến mốc báo cáo/phản biện/hội đồng thành deadline nộp cuối nếu portal quy định khác.

Nguồn kỹ thuật AWS đã đối chiếu:

- [Textract document quotas](https://docs.aws.amazon.com/textract/latest/dg/limits-document.html): hạn mức query/page hiện tại.
- [Synchronous processing](https://docs.aws.amazon.com/textract/latest/dg/sync.html) và [asynchronous processing](https://docs.aws.amazon.com/textract/latest/dg/async.html): loại tài liệu và API tương ứng.
- [Asynchronous API workflow](https://docs.aws.amazon.com/textract/latest/dg/api-async.html): SNS/SQS/Lambda nhận trạng thái; tránh lặp Get để dò trạng thái.
- [Supported languages](https://docs.aws.amazon.com/textract/latest/dg/supported-languages.html): ngôn ngữ được hỗ trợ theo API/feature; Queries và FORMS có nhóm hỗ trợ khác nhau.

## 7.2 Cổng sẵn sàng trước khi triển khai đầy đủ

Chỉ chốt thiết kế/code end-to-end sau khi nhóm có thể trả lời và ghi vào repo các mục sau:

1. Điền Project No, tên/MSSV thật, người phụ trách, region; xác nhận năm và ngày nộp trên portal.
2. Tạo Git repository và push bản khung; kiểm tra `.gitignore`, hai sinh viên có thể commit và mỗi người có thể giải thích toàn hệ thống.
3. Chốt mẫu dữ liệu: ít nhất 30 tài liệu giả, loại file, số trang, các trường cần trích xuất và bộ ground truth có thể chấm đúng/sai.
4. Chốt query config theo loại biểu mẫu, alias ổn định, giới hạn query/page và cách xử lý không tìm thấy/confidence thấp.
5. Vẽ architecture v1 và kiểm chứng quyền AWS thực tế (Textract, S3, Lambda, DynamoDB, API Gateway, SNS/SQS nếu chọn); không giả định có thể tạo IAM role mới.
6. Chốt API/UI và trạng thái xử lý tài liệu: uploaded, processing, succeeded, failed; xác định nơi lưu file gốc, response thô, kết quả đã chuẩn hóa và thời hạn URL.
7. Chốt kế hoạch so sánh Queries với FORMS trên cùng tài liệu và cùng ground truth; định nghĩa trước accuracy/coverage, confidence, latency và chi phí mỗi tài liệu.
8. Chốt IaC, bảo mật/ mã hóa, tags, monitoring, dọn dẹp và bằng chứng trước khi triển khai tài nguyên có thể phát sinh phí.

## 7.3 Trạng thái repo tại 11/12/2026

**Đã có:** 30 tài liệu mẫu tiếng Anh trong `samples/` (21 PDF, 9 JPG), `ground-truth.csv` (319 dòng dữ liệu + 1 header, 320 dòng vật lý), script sinh mẫu, field là slug tiếng Anh. Bộ mẫu đã qua cổng ngôn ngữ: tiếng Anh là ngôn ngữ chung duy nhất của cả Queries và FORMS. `config/query-config.json` đã có cho 9 loại giấy tờ (nhiều nhất 18 query/loại, trong hạn mức async 30) và đã merge vào `main` (merge commit `b44ac21`); trường `mode` đã bỏ vì nhánh xử lý do đuôi file quyết định. `config/check_query_config.py` chạy sạch: alias không trùng trong từng loại, không vượt hạn mức theo số trang thật trong CSV và theo đuôi file của từng loại, và phủ đủ field hai chiều với ground truth.

**Chưa thấy trong working tree:** architecture diagram, mã Lambda/API/UI, IaC, test/evidence AWS và worklog có nội dung. `Project No` vẫn là `P___`, hiện chưa có số. `README.md` ghi repo đã có người/ID nhưng chưa có Project No.

Đã xác nhận checkout có `.git`, branch `main` theo dõi `origin/main`, remote `origin` trỏ tới `https://github.com/CapyAura/intelligent-document-processing-idp.git`. HEAD lúc rà soát là `39ecc4d` (`feat: sinh đủ 30 biểu mẫu mô phỏng và ground truth`). Năm commit hiện thấy đều cùng author `CapyCoder`/cùng email; chưa có dấu vết đóng góp Git của SV2 như yêu cầu rubric. Tạo các commit tiếp theo từ đúng tài khoản/tác giả của từng người; không giả lập hoặc đổi tác giả commit. Chưa thấy worklog tuần nào có nội dung; AI log SV2 còn trống, AI log SV1 đã ghi hỗ trợ ngày 11/12 nhưng prompt ngày 10/12 vẫn là placeholder cần thay bằng prompt nguyên văn. Thư mục `.github/modernize/.runtime/agent-hooks/` chứa hook/telemetry phục vụ extension trên máy cá nhân, không thuộc sản phẩm AWS; xác nhận nguồn gốc và loại khỏi gói nộp nếu không phải thành phần có chủ đích.

Kết luận: **đủ để tiếp tục task nền và chạy thử Textract trên bộ mẫu; chưa đủ để triển khai end-to-end.** Các điểm chặn còn lại là Project No, quyền AWS/LabRole, architecture, đối chiếu alias với response thật và evidence.

Timeline chỉ có ngày/tháng. Nếu portal xác nhận năm 2026 thì hạn báo cáo tuần 1 là 11/12/2026 (ngày hôm nay tại lần rà soát này). Nộp tiến độ/giờ/evidence thực tế; không điền trước worklog hoặc tạo ảnh minh chứng không phản ánh AWS thật.

## 8. Chia việc và sở hữu file

Task chi tiết từng tuần nằm ở [TASKS.md](TASKS.md). Người mới vào nhóm đọc [ONBOARDING.md](ONBOARDING.md) trước.

Đề cho phép nhóm tối đa 2 người, mỗi người tối thiểu 8 giờ mỗi tuần. Cả hai phải sờ vào AWS account, không được một người làm hết rồi người kia chỉ viết báo cáo. Commit history phải có dấu vết của cả hai.

Để không conflict khi merge: mỗi file có đúng một người sở hữu, người kia không sửa vào. Bảng phân quyền đầy đủ ở ONBOARDING.md. Tài liệu và code tách theo thư mục, evidence tách theo `evidence/w<N>/sv1/` và `sv2/`, AI log mỗi người một file.

Hai mốc 04/01 (phản biện) và 12/01 (hội đồng) là bảo vệ chứ không phải ngày nộp bài, nên phải xong từ 01/01.

## 9. Mẫu worklog tuần

| Ngày | Việc đã làm | Giờ | Dịch vụ / tài nguyên | Bằng chứng | Lỗi gặp và cách sửa |
|---|---|---|---|---|---|
| dd/mm | Ví dụ: tạo S3 bucket `idp-docs-<acct>`, bật block public access | 2.0 | S3 | evidence/w1/s3-bucket.png; commit a1b2c3 | Bucket name trùng nên phải thêm account id vào tên |
| | | | | | |
| **Tổng** | | **≥ 8.0** | | | |

Ghi cả lỗi gặp và cách sửa. Đây là thứ giảng viên đọc kỹ nhất khi vấn đáp, và cũng là nguyên liệu cho mục "Problems met & lessons learned" của báo cáo.

## 10. AI log

Mỗi người ghi vào file riêng: [ai-log/sv1.md](ai-log/sv1.md) và [ai-log/sv2.md](ai-log/sv2.md). Tách hai file vì đây là thứ ghi liên tục cả tuần, để chung một file thì tuần nào cũng conflict.

Ghi ngay sau mỗi lần dùng AI, gồm prompt nguyên văn, phần AI tạo ra, và phần bạn đã sửa. Cuối tuần copy nguyên bảng vào form báo cáo tuần trên portal.

## 11. Việc cần làm tiếp theo

1. Chốt Project No còn đang để `P___`; đồng thời kiểm tra commit có tên/tài khoản thật của cả hai sinh viên trước các checkpoint tiếp theo.
2. Ghi lý do chọn tiếng Anh cho bộ mẫu (ràng buộc ngôn ngữ của Queries/FORMS) vào phần phương pháp của báo cáo và chuẩn bị trả lời khi vấn đáp. Bộ 30 file và ground truth đã sinh lại xong.
3. Xác minh LabRole và thiết kế luồng job hoàn tất. Chọn có/không dùng VPC theo architecture và quyền thật; đừng tạo VPC/NAT chỉ vì ví dụ tuần 1.
4. Vẽ architecture v1; query config v1 đã có, chỉ cần đối chiếu alias với block `QUERY` thật sau lần chạy pilot đầu tiên.
5. Chạy pilot trên 2–3 mẫu tương thích, lưu response tối thiểu, rồi mới estimate chi phí benchmark toàn bộ.
6. Theo dõi [TASKS.md](TASKS.md) để làm từng tuần; ghi worklog, AI log, tags và evidence đúng lúc.

## 12. Câu hỏi vấn đáp nên chuẩn bị trước

- Vì sao chọn Queries thay vì dùng FORMS rồi tự map key/value? Trả lời bằng số liệu so sánh của nhóm.
- Vì sao dùng luồng async? Tài liệu nhiều trang xử lý thế nào?
- Confidence lấy từ đâu, ngưỡng bao nhiêu thì coi là "cần duyệt tay", vì sao chọn ngưỡng đó?
- Lambda chạy bằng role nào, role đó có quyền gì, vì sao không tạo role riêng?
- Dữ liệu nằm ở đâu, ai đọc được, presigned URL hết hạn sau bao lâu?
- Nếu một query không tìm thấy thì hệ thống làm gì?
- Chi phí một lần chạy cả bộ 30 tài liệu là bao nhiêu, tính thế nào?
- Lỗi khó nhất từng gặp là gì, sửa ra sao?
