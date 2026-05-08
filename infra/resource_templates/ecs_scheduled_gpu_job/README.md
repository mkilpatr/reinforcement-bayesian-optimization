## Provisioning an auto-scaling GPU task cluster

Key infrastructure that is created:
 - an EC2 Launch Template
    - configured to launch the GPU-instance of your choice!
 - an EC2 Auto-Scaling Group (tied to the above Launch Template)
 - an ECS Cluster (tied to the above Auto-Scaling Group via a Capacity Provider)
    - the Cluster will grow/shrink the Auto-Scaling Group as needed to accommodate the number of tasks it has (including shrinking to zero!)
 - an ECS Task Definition (specifies which Docker Container to run when you start a new task)
    - the task assumes an IAM Role that has permission to read/write to an S3 Bucket
    - the task is securely passed Secrets when it is launched
 - an EventBridge Rule to launch a task on the schedule of your choice!

Other infrastructure that is created:
 - an S3 Bucket
 - a CloudWatch Log Group (where Tasks's logs are sent and retained for 12 months)

### Instructions

**Step 1:** Pick an AWS region.

All terraform commands (`init`, `plan`, `apply`, `destroy`) will check for the environment variable `AWS_REGION` to know which region you are working in. So, your first step is to choose a region, set your `AWS_REGION` environment variable, and stick to it. If you set up GitHub actions, you'll need to set this same environment variable there.

**Step 2:** Know where you terraform state file will be stored.

You'll need an S3 bucket to store the terraform state file. You can re-use an existing bucket (i.e. if you already have one for this project where you store other terraform state files), otherwise you need to create a new bucket manually. If you create a bucket manually, enable object versioning for it. Create it in the region where you want your other infrastructure to reside (from Step 1 above).

When you first run `terraform init` (whether you do this manually or via GitHub Actions), it will ask you for the name of this bucket and a path in it where you want your terraform state file to be stored.

**Step 3:** Edit the following files:

- `default.auto.tfvars`: Configure variables like bucket name, instance type. This file (in fact, all files named `auto.tfvars`) is automatically loaded by Terraform when you run `terraform apply`.
