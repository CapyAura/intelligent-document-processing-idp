# Nguồn yêu cầu gốc và vị trí trích dẫn

Tài liệu này là chỉ mục để truy vết từng task trong [TASKS.md](../TASKS.md) về câu yêu cầu ban đầu. Trích đoạn **B** được chép từ nội dung web mà nhóm dán vào cuộc trò chuyện; người gửi không kèm URL gốc. Trích đoạn **G** chỉ vị trí trong `Student_Project_Guide_and_Rubric.docx` có trong repo. File Excel `De_tai_thuc_hanh_AWS.xlsx` mà chính guide nhắc là nguồn danh mục đề tài hiện không có trong repo. Vì vậy không coi ghi chú do nhóm/AI diễn giải là trích dẫn từ file Excel chưa được cung cấp.

`B` = brief đề tài do nhóm cung cấp; `G` = guide/rubric DOCX trong repo; `D` = quyết định triển khai do nhóm chọn, không phải yêu cầu gốc.

## Brief đề tài do nhóm cung cấp

### B1 — Tên đề tài và sản phẩm tối thiểu {#b1-products}

Nguồn: nội dung `Pasted text.txt` do người dùng cung cấp, đoạn mở đầu “Use Textract's Queries feature…”.

> Use Textract's Queries feature to ask for specific information (dates, amounts, names) on scanned forms.
>
> Sản phẩm dự kiến: A set of >= 30 sample forms (contracts, applications); query configuration; Lambda processing and storing to DynamoDB; an interface to view results with confidence; comparison with AnalyzeDocument FORMS.

### B2 — Dịch vụ bắt buộc và dữ liệu {#b2-services}

Nguồn: cùng brief, mục “Yêu cầu SV / Specific requirements”.

> Specific requirements: Services: Textract, S3, Lambda, DynamoDB, API Gateway. Use only simulated documents.

### B3 — Phạm vi Phase 1 và hướng mở rộng {#b3-phases}

Nguồn: cùng brief, mục “Path to a large-scale special topic”.

> The 4-week course result is Phase 1 (a working version with report and evidence). Phases 2-3 are for the major design project, graduation special topic or student research; duration and group size are decided by the supervising lecturer.
>
> The research part needs a research question, an experimental method, measurements on AWS and a comparison with alternative approaches.
>
> Phase 2: automatic document-type classification. Phase 3: an approval workflow when confidence is low. Research: measuring automation effectiveness versus manual data entry.

### B4 — Kế hoạch theo tuần {#b4-week-plan}

Nguồn: cùng brief, mục “4-week plan”.

> Week 1: study the services, design the architecture, draw the diagram, set up the foundation (VPC/IAM LabRole/S3...), and apply tags. Week 2: implement the core features on AWS and test each component. Week 3: integration, security, monitoring (CloudWatch), and automation/IaC where applicable. Week 4: overall testing, cost optimization, resource cleanup, and writing the report and demo.

### B5 — Quy định nhóm, Lab, AI và bằng chứng {#b5-rules}

Nguồn: cùng brief, mục “General requirements”.

> Groups of up to 2 students; complete within 4 weeks; submit a weekly worklog recording each student's role and number of hours.
>
> LLM/AI ... may be used ... all resources must be actually deployed and run on AWS Learner Lab. State clearly which parts were AI-assisted; students must be able to explain every configuration/piece of code at the oral examination.
>
> Use only regions us-east-1/us-west-2; use LabRole/LabInstanceProfile (do not create IAM users/roles) ... Tag resources with Project/Owner; stop/delete resources after each session; report the final cost at the end of the round.
>
> Evidence: console/CLI screenshots (showing Account ID, Region and time), source code/templates on Git, report + architecture diagram, and a demo video of at most 10 minutes.

## Student Guide & Evaluation Rubric trong repo

Các locator dưới đây trỏ thẳng đến heading, tuần, tiêu chí hoặc mục checklist trong `Student_Project_Guide_and_Rubric.docx`.

| Mã | Vị trí chính xác trong DOCX | Trích dẫn gốc ngắn | Ý nghĩa để đối chiếu task |
|---|---|---|---|
| <a id="g21"></a>G21 | §2.1 Team and workload | “Each student works at least 8 hours per week”; “Both students must do hands-on work in the AWS account” | Giờ/tuần, worklog và cả hai cùng thao tác AWS. |
| <a id="g22"></a>G22 | §2.2 Use of AI / LLM tools; Appendix B | “Declare every significant use of AI”; “how you checked the result” | Khai báo AI và cách kiểm tra/hoàn thiện. |
| <a id="g23"></a>G23 | §2.3 AWS Learner Lab constraints | “Use only us-east-1 and us-west-2”; “Use LabRole”; “Never commit AWS credentials” | Region, LabRole, quotas và secrets. |
| <a id="g31"></a>G31 | §3, Week 1 checkpoint | “Architecture diagram v1”; “Git repository created; tagging plan”; “First resources created” | Diagram, Git, tag plan, nền tảng và worklog tuần 1. |
| <a id="g32"></a>G32 | §3, Week 2 checkpoint | “Core components deployed and working”; “Screenshots”; “Code / templates committed to Git” | Chức năng lõi, evidence, code và worklog tuần 2. |
| <a id="g33"></a>G33 | §3, Week 3 checkpoint | “Components integrated end-to-end”; “Security settings”; “CloudWatch”; “IaC or scripts to rebuild” | Tích hợp, bảo mật, monitoring và tái tạo. |
| <a id="g34"></a>G34 | §3, Week 4 checkpoint | “Test results and analysis”; “Cost report and cleanup evidence”; “Final report, demo video, AI usage declaration” | Test, chi phí, cleanup, báo cáo/demo/AI tuần 4. |
| <a id="g41"></a>G41 | §4, item 1 | “15–30 pages; written in your own words” | Báo cáo PDF/DOCX 15–30 trang, tự viết. |
| <a id="g42"></a>G42 | §4, item 2 | “using AWS icons; must match what you deployed” | Sơ đồ dùng AWS icons, khớp deployment. |
| <a id="g43"></a>G43 | §4, item 3 | “README explaining how to deploy and clean up”; “commit history from both students” | Source/template, deploy/cleanup và commit của cả hai. |
| <a id="g44"></a>G44 | §4, item 4 | “Account ID, Region and date/time”; “Do not crop or edit them” | Evidence từng thành phần với metadata nguyên gốc. |
| <a id="g45"></a>G45 | §4, item 5 | “≤ 10 minutes”; “system running live on AWS”; “both students” | Demo live, thời lượng và sự tham gia. |
| <a id="g46"></a>G46 | §4, item 6 và Appendix A | “4 weeks”; “Student”; “Total ≥ 8.0” | Worklog 4 tuần, theo từng SV và số giờ. |
| <a id="g47"></a>G47 | §4, item 7 và Appendix B | “AI usage declaration” | Bản khai dùng AI. |
| <a id="g48"></a>G48 | §4, item 8 | “Cost Explorer screenshot by service and tag”; “proof of cleanup” | Báo cáo chi phí và bằng chứng dọn dẹp. |
| <a id="g4r"></a>G4R | §4, Recommended report structure | “Introduction”; “Architecture”; “Implementation”; “Security”; “Testing & monitoring”; “Cost”; “Problems met & lessons learned”; “Team contribution table and AI usage declaration”; “References” | Các mục nên có trong báo cáo cuối. |
| <a id="g51"></a>G51 | §5, Criterion 1 Architecture & Design | “diagram that exactly matches the deployed system”; “Every service choice is justified” | Kiến trúc đúng và có lý do chọn dịch vụ. |
| <a id="g52"></a>G52 | §5, Criterion 2 Implementation on AWS | “All expected products ... deployed and working on AWS”; “Edge cases and errors are handled” | Sản phẩm chạy thật, xử lý lỗi/edge case. |
| <a id="g53"></a>G53 | §5, Criterion 3 Automation & Reproducibility | “rebuilt from IaC ... or scripts in Git”; “Meaningful commit history from both students” | Dựng lại được, README và commit 2 người. |
| <a id="g54"></a>G54 | §5, Criterion 4 Security & Lab Compliance | “least-privilege”; “encryption where relevant”; “all Learner Lab limits respected” | Quyền tối thiểu, mã hóa, tuân thủ. |
| <a id="g55"></a>G55 | §5, Criterion 5 Testing, Monitoring & Results | “Planned test scenarios with measured results”; “CloudWatch metrics/alarms/dashboard” | Test có số đo, CloudWatch và phân tích. |
| <a id="g56"></a>G56 | §5, Criterion 6 Cost Management & Cleanup | “Resources tagged”; “Cost Explorer ... by service/tag”; “proof of stop/delete” | Tag, phân tích chi phí và cleanup. |
| <a id="g57"></a>G57 | §5, Criterion 7 Report & Documentation | “in your own words, consistent with evidence”; “Problems met & lessons learned” | Báo cáo tự viết, nhất quán evidence, bài học thật. |
| <a id="g58"></a>G58 | §5, Criterion 8 Demo Video | “≤ 10 min”; “live system on AWS”; “both students explain” | Demo đáp ứng rubric. |
| <a id="g59"></a>G59 | §5, Criterion 9 Process, Teamwork & AI Transparency | “Complete weekly worklogs (≥ 8 h/week each)”; “full AI usage declaration” | Giờ, teamwork, worklog và AI minh bạch. |
| <a id="g6"></a>G6 | §6 Authorship Check; §6.4 How to prepare | “randomly selects 5 items”; “make sure you can explain each setting” | Cả hai hiểu sản phẩm và phần AI hỗ trợ. |
| <a id="g7"></a>G7 | §7 Pre-Submission Checklist | “All expected products”; “Both students have read the whole report” | Rà gói nộp và khả năng giải thích toàn bài. |

## Quy tắc diễn giải

- Một task mang mã **B** hoặc **G** được yêu cầu trực tiếp bởi brief/rubric tương ứng.
- Hậu tố **D** là cách làm nhóm chọn để đáp ứng yêu cầu, không được trình bày trong báo cáo như câu chữ bắt buộc của giảng viên. Ví dụ: tên API route, schema `docId`, 3 tài liệu thử, ngưỡng confidence, presigned URL 5 phút, CloudFormation/SAM, SNS/SQS hay định dạng log.
- Các ví dụ về metric (precision/recall/coverage/latency/chi phí mỗi tài liệu) là phương pháp nhóm đề xuất để đáp ứng B3/G55; brief không chỉ định công thức hay ngưỡng cụ thể.
- AWS Query/FORMS language compatibility là kiểm tra khả thi kỹ thuật bổ sung, không phải điều kiện ngôn ngữ do brief đặt ra. Nhóm đã chọn tiếng Anh cho bộ mẫu vì đây là ngôn ngữ duy nhất nằm trong cả hai nhóm hỗ trợ; bộ 30 file trong `samples/` đã sinh lại theo lựa chọn này. Nguồn hiện hành: [Supported languages](https://docs.aws.amazon.com/textract/latest/dg/supported-languages.html).
