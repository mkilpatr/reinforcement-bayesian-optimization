## Provisioning storage (`S3`) and compute (`ec2`)

Almost all ML projects need data storage and compute resources. This example shows how to use Terraform to provision a S3 bucket and an EC2 compute instance.

Permissions are automatically granted to the new EC2 instance so that it has read/write access to the new S3 bucket.

### Instructions

**Step 1:** Pick an AWS region.

All terraform commands (`init`, `plan`, `apply`, `destroy`) will check for the environment variable `AWS_REGION` to know which region you are working in. So, your first step is to choose a region, set your `AWS_REGION` environment variable, and stick to it. If you set up GitHub actions, you'll need to set this same environment variable there.

**Step 2:** Know where you terraform state file will be stored.

You'll need an S3 bucket to store the terraform state file. You can re-use an existing bucket (i.e. if you already have one for this project where you store other terraform state files), otherwise you need to create a new bucket manually. If you create a bucket manually, enable object versioning for it. Create it in the region where you want your other infrastructure to reside (from Step 1 above).

When you first run `terraform init` (whether you do this manually or via GitHub Actions), it will ask you for the name of this bucket and a path in it where you want your terraform state file to be stored.

**Step 3:** Edit the following files:

- `default.auto.tfvars`: Configure variables like bucket name, instance type. This file (in fact, all files named `auto.tfvars`) is automatically loaded by Terraform when you run `terraform apply`.

## TODO

- add elastic ip
- add an example ec2 instance without public ip
