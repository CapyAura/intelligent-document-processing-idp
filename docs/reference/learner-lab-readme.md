# AWS Academy Learner Lab - Readme (bản lưu)

Bản copy nguyên văn từ trang Readme của Learner Lab, SV1 dán ngày 11/12/2026. Nguồn ghi "Instructions last updated: 2025-06-24". Đây là bản lưu để đọc offline và trích dẫn khi viết báo cáo; nếu màn hình Lab ghi khác bản này thì tin màn hình.

Mục lục gốc: Environment Overview, Environment Navigation, Access the AWS Management Console, Region restriction, Service usage and other restrictions, Using the terminal in the browser, Running AWS CLI commands, Using the AWS SDK for Python, Preserving your budget, Accessing EC2 Instances, SSH Access to EC2 Instances, SSH Access from Windows, SSH Access from a Mac.

## Environment Overview

This Learner Lab provides a sandbox environment for ad-hoc exploration of AWS services.

This environment is long-lived. When the session timer runs to 0:00, the session will end, but any data and resources that you created in the AWS account will be retained. If you later launch a new session (for example, the next day), you will find that your work is still in the lab environment.

Running EC2 instances will be stopped and then automatically restarted the next time you start a session. SageMaker notebook instances will be stopped, but not restarted the next time you start a session. SageMaker canvas apps will remain running unless you delete them.

**IMPORTANT:** Monitor your lab budget in the lab interface above. Whenever you have an active lab session, the latest known remaining budget information will display at the top of this screen. This data comes from AWS Budgets which typically updates every 8 to 12 hours. Therefore the remaining budget that you see may not reflect your most recent account activity. If you exceed your lab budget your lab account will be disabled and all progress and resources will be lost. Therefore, it is important for you to manage your spending. Read about how to preserve your budget.

## Environment Navigation

Use the Readme link above to return to these instructions at any time.

Use the AWS Details link above to access information about your environment.

Tip: you can resize this panel at anytime by dragging the bar to the left of these instructions to make it wider or narrower.

Use the Reset link above if you ever want to reset your AWS account back to the way it was in the beginning, before you ever ran sessions of this lab environment. Note that it will not reset your budget. **CAUTION:** if you choose reset and then choose Yes to confirm that you do want to reset, you will permanently delete everything that you have created or stored in the AWS account.

## Access the AWS Management Console

At the top of these instructions, choose Start Lab to start the lab session.

The lab session is started and session information is displayed.

A timer above shows the time remaining in the session.

Tip: You can refresh the session length at any time by choosing Start Lab again before the timer reaches 0:00.

Choose the Readme link to return to these instructions.

Connect to the AWS Management Console by choosing the AWS link above the terminal window.

You should be connected to the AWS Management Console.

Tip: If a new browser tab does not open, a banner or icon is usually at the top of your browser with the message that your browser is preventing the site from opening pop-up windows. Choose the banner or icon, and then choose Allow pop-ups.

Tip: if you are interested in interacting with the AWS account programmatically, read the "Using the terminal in the browser" section below for details.

## Region restriction

All service access is limited to the us-east-1 and us-west-2 Regions unless mentioned otherwise in the service details below. If you load a service console page in another AWS Region you will see access error messages.

## Service usage and other restrictions

The following services can be used. Specific limitations apply as documented. Any attempt to exceed a service limit, may result in immediate deactivation of the AWS account and all resources in the account may be immediately deleted. Services restrictions are subject to change.

- **Amazon API Gateway** - This service can assume the LabRole IAM role.
- **AWS App Mesh**
- **Application Auto Scaling** - This service can assume the LabRole IAM role.
- **Amazon Athena** - This service can assume the LabRole IAM role.
- **Amazon Aurora**
- **AWS Backup**
- **AWS Batch** - This service can assume the LabRole IAM role.
- **AWS Certificate Manager (ACM)**
- **AWS CloudFormation** - This service can assume the LabRole IAM role.
- **AWS CloudShell** - You can use Amazon Q suggestions in CloudShell if you switch from the default Bash to Z shell by running the `zsh` command.
- **AWS CloudTrail** - This service can assume the LabRole IAM role. You can create a CloudTrail, but you cannot enable CloudWatch logging for the trail.
- **Amazon CloudWatch**
- **AWS CodeCommit** - This service can assume the LabRole IAM role.
- **AWS CodeDeploy** - This service can assume the LabRole IAM role.
- **AWS Config**
- **AWS Cost and Usage Report**
- **AWS Cost Explorer**
- **AWS DeepComposer**
- **AWS DeepLens**
- **AWS DeepRacer** - This service can assume the LabRole IAM role.
- **AWS Directory Service**
- **Amazon DynamoDB** - This service can assume the LabRole IAM role.
- **Amazon EC2 Auto Scaling** - This service can assume the LabRole IAM role. Supported instance types: nano, micro, small, medium, and large. Recommendation: size to your actual need to avoid using up your cost budget.
- **AWS Elastic Beanstalk** - This service can assume the LabRole IAM role. For Service role, choose LabRole. If the environment is in the us-east-1 AWS Region, for EC2 key pair choose `vockey` and for IAM instance profile choose `LabInstanceProfile`. Supported instance types: nano, micro, small, medium, and large. If you attempt to launch a larger instance type, it will be terminated.
- **Amazon Elastic Block Store (EBS)** - Maximum volume size is 100GB. PIOPS not supported.
- **Amazon Elastic Compute Cloud (EC2)** - This service can assume the LabRole IAM role.
  - Supported AMIs: available in us-east-1 or us-west-2 (Quick Start AMIs, My AMIs, Community AMIs). AWS Marketplace AMIs are not supported. AMIs such as MacOS that must launch as a dedicated instance or on a dedicated host are also not supported.
  - Supported instance types: nano, micro, small, medium, and large. On-Demand instances only.
  - Concurrently running instances limits per supported region: maximum of 9 concurrently running EC2 instances, regardless of instance size. If you attempt to launch more, the excess instances will be terminated (and 9 will be left running). This limit applies across all services that create instances visible in the EC2 console.
  - Maximum of 32 vCPU used by concurrently running instances, regardless of instance size or instance count. This limit also applies across all services that create instances visible in the EC2 console.
  - Caution: any attempt to have 20 or more concurrently running instances (regardless of size) will result in immediate deactivation of the AWS account and all resources in the account will be immediately deleted.
  - EBS volumes: sizes up to 100 GB, type must be gp2, gp3, sc1, or standard.
  - Key pairs: if you are creating an EC2 instance in any AWS Region other than us-east-1, the `vockey` key pair will not be available; create and download a new key pair when creating the instance.
  - The EC2 Fleet feature is not supported in Learner Labs.
  - A role named `LabRole` and an instance profile named `LabInstanceProfile` have been pre-created for you.
  - When your session ends, the lab environment may place any running instances into a 'stopped' state. If you have enabled "Stop protection" on any instances, this protection will be removed when the session ends and the instance will still be stopped; it will not be re-enabled automatically.
  - When you start a new session, the lab environment will start all instances that were previously stopped by you or stopped by the lab environment when the lab session ended.
  - Instances that have been stopped and started again will be assigned a new IPv4 public IP address unless you have an elastic IP address associated with the instance.
  - Recommendation: stop any running EC2 instances before you are done using the account for the day (and terminate them if no longer needed).
- **Amazon Elastic Container Registry (ECR)** - The LabRole IAM role has read-only access to this service and as a console user you have write access to this service.
- **Amazon Elastic Container Service (ECS)** - Supported instance types: nano, micro, small, medium, and large. When creating a task definition, be sure to set LabRole as the task role and task execution role.
- **Amazon Elastic File System (EFS)** - This service can assume the LabRole IAM role.
- **Amazon Elastic Kubernetes Service (EKS)** - This service can assume the IAM Roles having identifier LabEksClusterRole created for Cluster and Node.
- **Elastic Load Balancing (ELB)** - This service can assume the LabRole IAM role.
- **Amazon Elastic MapReduce (EMR)** - This service can assume the LabRole IAM role. Supported instance types: nano, micro, small, medium, and large. Note: an EMR cluster will not continue to work if your session ends.
- **Amazon ElastiCache**
- **Amazon EventBridge** - This service can assume the LabRole IAM role. Use LabRole if creating an EventBridge Pipe.
- **AWS Fargate** - This service can assume the LabRole IAM role.
- **AWS Glue** - This service can assume the LabRole IAM role. Limits for Glue ETL jobs: allowed worker type G.1X or Standard, maximum 10 workers, maximum concurrency 1.
- **AWS Glue DataBrew** - This service can assume the LabRole IAM role.
- **Amazon GuardDuty**
- **AWS Health**
- **AWS Identity and Access Management (IAM)** - Extremely limited access. You cannot create users or groups. You cannot create roles, except that you can create service-linked roles. Service role creation is generally permitted. If the service needs to create a role for you, you may need to retry role creation if it fails the first time. A role named `LabRole` has been pre-created for you; it grants many AWS services access to other AWS services and has permissions very similar to the permissions you have as a user in the console. Example uses: attach LabRole via `LabInstanceProfile` to an EC2 instance; attach LabRole to a Lambda function so the function can access S3, CloudWatch, RDS, or another service; attach LabRole to a SageMaker notebook instance.
- **Amazon Inspector**
- **AWS IoT 1-Click**
- **AWS IoT Core** - This service can assume the LabRole IAM role.
- **AWS IoT Greengrass**
- **AWS Key Management Service (KMS)** - This service can assume the LabRole IAM role.
- **Amazon Kinesis** - If creating a Kinesis Data Analytics Studio notebook, choose "Create with custom settings" and choose LabRole in the IAM settings area. If creating a Kinesis Delivery Stream, choose "Advance settings" and use the existing LabRole.
- **AWS Lambda** - Tip: attach the existing LabRole to any function that you create if that function will need permissions to interact with other AWS services. A maximum of 10 concurrent running Lambda execution environment instances are permitted.
- **Amazon Machine Learning (Amazon ML)**
- **AWS Marketplace Subscriptions** - Extremely limited read-only access.
- **AWS Mobile Hub**
- **AWS OpsWorks**
- **Amazon Q Developer** - Offers inline code suggestions in a variety of code editors including the AWS Lambda code editor. Some IDEs refer to the auto-suggestion feature as CodeWhisperer.
- **Amazon Redshift** - This service can assume the LabRole IAM role. Supported instance type: ra3.large. Supported cluster size: maximum two instances.
- **Amazon Rekognition** - This service can assume the LabRole IAM role. Limits: Detected Face Limit 1000, Detected Label Limit 1000, Max Inference Unit 1, InService Inference Unit 1.
- **Amazon Relational Database Service (RDS)** - This service can assume the LabRole IAM role. Supported engines: Aurora (Provisioned), Oracle, Microsoft SQL, MySQL, PostgreSQL, MariaDB. In a CloudFormation template, specify the engine type using lower-case letters. Supported instance types: nano, micro, small, and medium (choose Burstable classes). Supported storage: EBS up to 100 GB, General Purpose SSD (gp2); PIOPS not supported. On-Demand DB instance class types only. Enhanced monitoring is not supported (uncheck this default setting). Caution: when a lab session ends, the lab environment may not stop an RDS instance or cluster you leave running; and a stopped RDS instance left stopped for seven days is started again automatically by AWS.
- **AWS Resource Groups & Tag Editor** - This service can assume the LabRole IAM role.
- **Amazon Route 53** - You cannot register a domain.
- **Amazon SageMaker** - This service can assume the LabRole IAM role. Supported instance types: ml.t3.medium, ml.t3.large, ml.t3.xlarge, ml.m5.large, ml.m5.xlarge, ml.c5.large, ml.c5.xlarge only. Maximum SageMaker Notebooks: 2. Maximum SageMaker Apps: 2. Domain setup uses an existing role (LabRole); network settings can be VPC only or public internet access; the default VPC and its public subnets are acceptable. There is limited support for Studio, Canvas and JumpStart features. When using Canvas or Studio, log out when done and delete apps no longer needed.
- **AWS Secrets Manager** - This service can assume the LabRole IAM role.
- **AWS Security Hub**
- **AWS Security Token Service (STS)**
- **AWS Serverless Application Repository (SAR)**
- **AWS Service Catalog** - This service can assume the LabRole IAM role.
- **Amazon Simple Notification Service (SNS)** - This service can assume the LabRole IAM role.
- **Amazon Simple Queue Service (SQS)** - This service can assume the LabRole IAM role.
- **Amazon Simple Storage Service (S3)** - This service can assume the LabRole IAM role.
- **Amazon Simple Storage Service Glacier (S3 Glacier)** - You cannot create a vault lock.
- **Amazon Simple Workflow Service (SWF)**
- **AWS Step Functions**
- **AWS Systems Manager (SSM)** - A role named LabRole and an instance profile named LabInstanceProfile have been pre-created for you.
- **Amazon Textract**
- **AWS Trusted Advisor**
- **Amazon Virtual Private Cloud (Amazon VPC)** - You can create customer gateways, virtual private gateways, and Site-to-Site VPN connections. Caution: a VPN connection is not removed when your lab session ends, and it costs about $0.05 per hour. Delete the VPN connection when you finish your lab, before you stop the lab session.
- **AWS WAF - Web Application Firewall**
- **AWS Well-Architected Tool**

## Accessing a Terminal in the browser

AWS CloudShell is an AWS service that provides a terminal in the browser. You can access it in the AWS Management Console, at the top of the screen, by choosing the AWS CloudShell icon.

Other ways to access a terminal in the browser: launch an EC2 instance to which you have attached the LabInstanceProfile (which attaches the LabRole IAM role) and then connect to the terminal on it using EC2 Instance Connect.

Further tips:

- AWS CloudShell and EC2 instances of type Amazon Linux 2 have the AWS CLI client already installed.
- AWS CloudShell has AWS account credentials pre-configured in the environment.

## Running AWS CLI commands

Example command to try in a terminal:

```
aws ec2 describe-instances
```

See the AWS CLI Command Reference documentation for details.

## Using the AWS SDK for Python

AWS CloudShell also has Python 3 installed with the boto3 library available:

```
$ python3
>>> import boto3
>>> ec2 = boto3.client('ec2', region_name='us-east-1')
>>> ec2.describe_regions()
>>> exit()
$
```

## Preserving your budget

Remember, if you exceed your lab budget your lab account will be disabled and all progress and resources will be lost.

Suggestions to avoid overspending:

- Launch only the number of instances you need, sized to your requirements.
- Typically, it is compute-type resources that you leave running that most quickly use up your budget. Turn these off when no longer needed, or better yet, delete them. Example compute-type resources: EC2, RDS, NAT Gateway; SageMaker notebook instances and Canvas apps; EMR, ECS or EKS clusters; Elastic Beanstalk applications.
- Use the AWS Pricing Calculator to estimate cost.

Additional suggestions for how to reduce cost:

- Discover what resources exist in your account using the Tag Editor feature. Open the Resource Groups & Tag Editor console and choose Tag Editor. For Regions, choose us-east-1 and us-west-2 and for Resource types, choose All supported resource types, then choose Search resources. Ignore the permission warnings. Some resources already existed in your account when you started the lab and will not use a significant amount of budget. These include IAM resources, two Lambda functions, a number of security groups and other VPC-related resources. Other resources in the results may be yours and no longer needed.
- Build your solutions using CloudFormation templates, then delete the stack when the resources are no longer needed, and re-create the stack from the same template in a later session.
- Access AWS Trusted Advisor and review the cost optimization results.

## Accessing EC2 Instances

When launching EC2 instances in the default us-east-1 Region in this environment, choose the option to use the existing key pair named `vockey` at the time of launch. Then:

- Choose the AWS Details link. On Windows, choose Download PPK and save `labsuser.ppk`. On macOS, choose Download PEM and save `labsuser.pem`.

To connect via Remote Desktop to a Windows EC2 instance: EC2 console, choose Instances, choose the instance, Actions, Get Windows Password, browse to `labsuser.pem`, choose Decrypt Password, then use the connection details with an RDP client.

## SSH access to an EC2 Instance you launch

Assuming you launched the instance with the `vockey` key pair and opened TCP port 22 in the instance's security group, you can also SSH using the terminal beside these instructions, which already has the key pair:

```
ssh -i ~/.ssh/labsuser.pem ec2-user@<public-ip>
```

### Windows Users: Using SSH to Connect

Use PuTTY: download it if needed; in Connection set "Seconds between keepalives" to 30; in Session set Host Name to the instance's IPv4 Public IP; under Connection, SSH, Auth, browse to the `.ppk` file; choose Open, trust the host, and log in as `ec2-user`.

### macOS and Linux Users: Using SSH to Connect

Choose AWS Details, Download PEM, save `labsuser.pem` (usually to Downloads). In a terminal, `cd` to that directory, run `chmod 400 labsuser.pem`, copy the instance's IPv4 Public IP from the EC2 console, then:

```
ssh -i <filename>.pem ec2-user@<public-ip>
```

Type `yes` on the first connection. No password prompt when using the key pair.

---

© 2022 Amazon Web Services, Inc. and its affiliates. All rights reserved. This work may not be reproduced or redistributed, in whole or in part, without prior written permission from Amazon Web Services, Inc. Commercial copying, lending, or selling is prohibited.
