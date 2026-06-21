# AWS Resource Discovery Tool

This tool performs discovery and inventory of AWS resources, exporting the results into organized CSV files. It is specifically designed to be lightweight, easy to run, and highly suitable for execution **directly within AWS CloudShell**.

The script's output is neatly saved into a timestamped directory, provides an aggregated summary (`summary.csv`), an audit-ready error report (`errors.csv`), and automatically compresses the results into a `.zip` file for straightforward downloading.

## 🚀 Prerequisites

To run this tool, ensure your environment meets the following requirements:
- **Python 3.7+**
- **Boto3** (AWS SDK for Python)

*If you are running this within **AWS CloudShell**, Python 3 and Boto3 are typically pre-installed. Otherwise, or if you are running it locally, install Boto3 using:*

```bash
pip3 install boto3 botocore
```

Additionally, the environment executing the script **must have adequate IAM Permissions (Credentials)** to perform `Describe*` or `List*` operations (e.g., the `ReadOnlyAccess` managed policy attached to your CloudShell environment or IAM user/role).

## 📂 Supported Resources

The tool is divided into 6 modules based on AWS resource categories:

1. **Compute** (`aws_discovery_compute.py`)
   - EC2 Instances, EBS Volumes, Key Pairs
   - **EKS Clusters, ECS Clusters, ECR Repositories**
2. **Network** (`aws_discovery_network.py`)
   - VPCs, Subnets, Internet Gateways, NAT Gateways, Route Tables, Security Groups, Elastic IPs
3. **Database** (`aws_discovery_database.py`)
   - RDS Instances, DB Subnet Groups, DB Parameter Groups
4. **IAM** (`aws_discovery_iam.py`)
   - IAM Instance Profiles, IAM Roles (Specifically identifying those with EC2 Trust Policies)
5. **IAM Users** (`aws_discovery_iam_users.py`)
   - IAM Users, User Groups, Group Policies, Direct User Policies
6. **Supporting** (`aws_discovery_supporting.py`)
   - S3 Buckets, Load Balancers, Target Groups, Route53 Hosted Zones, CloudWatch Log Groups

## 🛠 Usage Instructions

The primary entry point to execute the discovery process is `run_discovery.py`.

### 1. Run All Categories (Default)
Simply run the main script without any arguments to discover all resource categories. By default, it uses the `ap-southeast-3` (Jakarta) region or the region defined in your environment variables.

```bash
python3 run_discovery.py
```

### 2. Specify AWS Region (Single or Multi-Region Manual)
Use `--region` to discover resources in one or more regions.

Single region:
```bash
python3 run_discovery.py --region ap-southeast-1
```

Multiple regions (manual list, comma-separated):
```bash
python3 run_discovery.py --region ap-southeast-3,ap-southeast-1
```

> Global resources like IAM and Route53 are still discovered via global endpoints and reported as `Global`.

### 3. Run Specific Categories (Filtering)
If you only need to inventory specific components, such as Network and Compute:

```bash
python3 run_discovery.py --compute --network
```

To inventory IAM users, their groups, group policies, and direct user policies:

```bash
python3 run_discovery.py --iam-users
```

### 4. Skip ZIP Creation
The tool automatically creates a ZIP archive at the end of the process. If you wish to skip ZIP creation:

```bash
python3 run_discovery.py --no-zip
```

---

## 📁 Output Structure

Upon completion, the tool generates an output directory and a ZIP archive.

Example structure:

```text
aws_discovery_20260621_153000/
├── summary.csv
├── errors.csv
├── compute/
│   └── compute_20260621_153000.csv
├── database/
│   └── database_20260621_153000.csv
├── iam/
│   └── iam_20260621_153000.csv
├── iam_users/
│   └── iam_users_20260621_153000.csv
├── network/
│   └── network_20260621_153000.csv
└── supporting/
    └── supporting_20260621_153000.csv

aws_discovery_20260621_153000.zip
```

- **Category Directories**: Each category has its own subfolder containing the raw discovery data (CSV format).
- **`summary.csv`**: A top-level CSV file containing the aggregated count of successfully discovered resources per category.
- **`errors.csv`**: Audit-ready error log with category/resource/region/API operation/message for failed calls.
- **ZIP Archive**: Contains the entire output folder, ready to be downloaded (highly useful in AWS CloudShell where you can simply click `Actions > Download file` and provide the `.zip` file path).