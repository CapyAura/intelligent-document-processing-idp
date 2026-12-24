# Worklog tuần 3 - SV2

-   Sinh viên: Phạm Nguyễn Vương Quốc - 24110126
-   Tuần 3: 18/12/2026 - 25/12/2026
-   Phạm vi: Kiểm tra CloudWatch Logs, thiết lập Dashboard và Alarms
    giám sát Lambda; thực hiện Security Review các dịch vụ AWS hiện có,
    kiểm thử và thu thập evidence phía SV2 trên AWS account riêng.

  --------------------------------------------------------------------------------------------------------------------------------------------------------
  Ngày         Việc đã làm      Giờ        Dịch vụ / tài nguyên    Bằng chứng                                            Lỗi gặp và cách sửa
  ------------ ---------------- ---------- ----------------------- ----------------------------------------------------- ---------------------------------
  21/12/2026   Kiểm tra         1.5        Amazon CloudWatch Logs, `evidence/w3/sv2/01-cloudwatch-logs-docid.jpg`        Log chứa nhiều sự kiện từ các lần
               CloudWatch Logs,            AWS Lambda `idp-api`                                                          xử lý khác nhau; sử dụng `docId`
               xác định các                                                                                              để lọc và đối chiếu các sự kiện
               structured log                                                                                            thuộc cùng một tài liệu
               events trong                                                                                              
               vòng đời xử lý                                                                                            
               tài liệu; lọc                                                                                             
               log theo `docId`                                                                                          
               để truy vết các                                                                                           
               bước tạo tài                                                                                              
               liệu, khởi chạy                                                                                           
               Textract,                                                                                                 
               polling và hoàn                                                                                           
               tất xử lý                                                                                                 

  21/12/2026   Thiết lập        2.0        Amazon CloudWatch       `evidence/w3/sv2/02-cloudwatch-dashboard.jpg`         Cần cấu hình đúng dimension
               CloudWatch                  Dashboard, AWS Lambda                                                         `FunctionName=idp-api`, statistic
               Dashboard theo              `idp-api`                                                                     và period cho từng metric để
               dõi Lambda                                                                                                dashboard phản ánh hoạt động
               Invocations,                                                                                              Lambda
               Errors và                                                                                                 
               Duration; kiểm                                                                                            
               tra các widget                                                                                            
               và metric được                                                                                            
               hiển thị                                                                                                  

  23/12/2026   Tạo CloudWatch   2.0        Amazon CloudWatch       `evidence/w3/sv2/03-cloudwatch-alarms-created.jpg`;   Alarm ban đầu ở trạng thái
               Alarms cho                  Alarms, AWS Lambda      `evidence/w3/sv2/11-cloudwatch-alarms-ok.jpg`; commit `INSUFFICIENT_DATA` do chưa có
               Lambda Errors và            `idp-api`               `0d9cba1`                                             datapoint; thực hiện request hợp
               Duration; kiểm                                                                                            lệ và kiểm tra lại, cả hai alarm
               tra threshold,                                                                                            chuyển sang `OK`
               chu kỳ đánh giá                                                                                           
               và trạng thái                                                                                             
               alarm sau khi có                                                                                          
               metric từ                                                                                                 
               request kiểm thử                                                                                          
               hợp lệ                                                                                                    

  24/12/2026   Thực hiện        2.0        Amazon S3, AWS Lambda,  `evidence/w3/sv2/04-s3-public-access.jpg` đến         Không thể đọc đầy đủ nội dung một
               Security Review             IAM LabRole, Amazon     `10-api-gateway-authorization.jpg`;                   số IAM policies do
               các dịch vụ AWS             DynamoDB, API Gateway   `evidence/w3/sv2/12-iam-role-policies.jpg`;           `iam:GetPolicy` bị explicit deny
               hiện có: kiểm                                       `evidence/w3/sv2/13-s3-cors-configuration.jpg`        trong Learner Lab; ghi nhận giới
               tra S3 Block                                                                                              hạn và không kết luận đã xác minh
               Public Access,                                                                                            đầy đủ Least Privilege
               Versioning,                                                                                               
               Encryption at                                                                                             
               Rest, CORS; rà                                                                                            
               soát Lambda                                                                                               
               configuration,                                                                                            
               IAM                                                                                                       
               Role/policies,                                                                                            
               DynamoDB                                                                                                  
               encryption và                                                                                             
               API Gateway                                                                                               
               authorization                                                                                             

  24/12/2026   Kiểm tra          2.0       API Gateway, Amazon S3, `evidence/w3/sv2/14-api-gateway-https.jpg`;           Xác minh request PUT lên S3 sử
               Encryption in               AWS Lambda, Browser     `15.1-s3-presigned-url-https.jpg`;                    dụng HTTPS và thành công.
               Transit qua                 DevTools, source code   `15.2-s3-presigned-url-https.jpg`;                    `PRESIGN_EXPIRES=900` tương đương
               HTTPS đối với                                       `16-s3-sigv4-configuration.jpg`;                      15 phút, khác profile 5 phút
               API Gateway và                                      `17-presigned-url-expiration.jpg`                     trong `docs/TASKS.md`; chưa tự ý
               S3; kiểm thử PUT                                                                                          thay đổi khi chưa thống nhất với
               lên S3 bằng                                                                                               nhóm
               presigned URL;                                                                                            
               rà soát cấu hình                                                                                          
               SigV4 và thời                                                                                             
               hạn presigned                                                                                             
               URL trong source                                                                                          
               code                                                                                                                                                                                              
  --------------------------------------------------------------------------------------------------------------------------------------------------------

**Tổng: 9.5 giờ**

