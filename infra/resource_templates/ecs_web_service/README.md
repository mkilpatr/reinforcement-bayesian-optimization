## Provisioning a modern web service with AWS ECS (Elastic Container Service)

**NOTE:** When you run this demo in the KungFu AWS account, it deploys under the domain name [www.kungfu-dev.com](https://www.kungfu-dev.com). That is a domain name we use specificually for this sort of experimental devops-type work.

Modern web services are:
 - scalable (as needed; this setup _can_ scale but doesn't _need_ to scale)
 - no-downtime deployable (i.e. new version is deployed alongside old version, then the old version is drained)
 - secure:
    - service is not directly exposed on the internet; a load balancer filters malformed traffic
    - the same load balancer can do SSL termination (with an easy-to-add SSL cert)
    - the service can be passed runtime secrets in a secure way
 - debuggable (all logs are kept for 12 months!)

This infrastructure supports those things!

Key infrastructure that is created:
 - an EC2 Launch Template
 - an EC2 Auto-Scaling Group (tied to the above Launch Template)
    - with a Security Group that restricts traffic to be only from the Load Balancer
 - an ECS Cluster (tied to the above Auto-Scaling Group via a Capacity Provider)
    - the Cluster will grow/shrink the Auto-Scaling Group as needed to accommodate the number of tasks it has (including shrinking to zero!)
 - an ECS Service (to run on the above Cluster)
 - an ECS Task Definition (specifies which Docker Container to run on the Service; this is your web service!)
    - the task assumes an IAM Role that has permission to read/write to an S3 Bucket
    - the task is securely passed Secrets when it is launched (**UNCOMMENT `secrets.tf` and a few lines in the task definition too**)
 - a Load Balancer
    - routes requests to the Service
    - can terminate SSL (with an easy-to-add SSL cert)
    - has a Security Group to allow traffic from open-internet on port 80 and 443
    - forwards all `http` traffic to `https`
    - forwards root domain traffic to the `www` subdomain
 - an SSL certificate (via AWS Certificate Manager)
    - integrates with the Load Balancer
    - deploys under [www.kungfu-dev.com](https://www.kungfu-dev.com)
 - AWS Cognito for user authentication:
    - integrates with the Load Balancer so that only authenticated users are allowed through!

Other infrastructure that is created:
 - an S3 Bucket
 - a CloudWatch Log Group (where Service's logs are sent and retained for 12 months)

### Instructions

**Step 1:** Pick an AWS region.

All terraform commands (`init`, `plan`, `apply`, `destroy`) will check for the environment variable `AWS_REGION` to know which region you are working in. So, your first step is to choose a region, set your `AWS_REGION` environment variable, and stick to it. If you set up GitHub actions, you'll need to set this same environment variable there.

**Step 2:** Know where you terraform state file will be stored.

You'll need an S3 bucket to store the terraform state file. You can re-use an existing bucket (i.e. if you already have one for this project where you store other terraform state files), otherwise you need to create a new bucket manually. If you create a bucket manually, enable object versioning for it. Create it in the region where you want your other infrastructure to reside (from Step 1 above).

When you first run `terraform init` (whether you do this manually or via GitHub Actions), it will ask you for the name of this bucket and a path in it where you want your terraform state file to be stored.

**Step 3:** Edit the following files:

- `default.auto.tfvars`: Configure variables like bucket name, instance type. This file (in fact, all files named `auto.tfvars`) is automatically loaded by Terraform when you run `terraform apply`.
