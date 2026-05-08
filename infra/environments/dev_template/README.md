# Cloud Vagabond with Terraform
This template enables you to easily set up and deploy a personal workstation. You can choose from a couple instance types depending on your compute needs. This README will walk you through how to configure, deploy, and use your workstation

## Requirements

- [Terraform CLI](https://developer.hashicorp.com/terraform/install)
- [AWS CLI](https://docs.aws.amazon.com/cli/v1/userguide/install-macos.html)


## Recommendations

To easily use your existing credentials through ssh, add block below to the top of your `~/.ssh/config`.

```
Host *
  AddKeysToAgent yes
  UseKeychain yes
  ForwardAgent yes
```

This will allow you to use your git and other credentials on new machines without creating new SSH key pairs.

*How it works:*
The provided SSH configuration automatically adds your private keys to ssh-agent, uses your operating system's keychain for passphrase storage, and enables SSH agent forwarding for all hosts you connect to. This streamlines your SSH connections by remembering credentials and enabling secure "hopping" between servers.


## How to set up your personal developer machine

*Set up and configure:*
- Copy and paste the `dev_template` directory to a new personal directory within `infra/environments`. (If you are collaborating with this repository, this preserves the template for others). 
- Set the parameters in the following files
  - `default.auto.tfvars`: This specifies values for the variables defined in `variables.tf`. This file defines all the unique identifiers of your custom instance. You may find the example file helpful for formatting.
  - `backend.tf`: This defines the location where your `tfstate` file is saved, which is how Terraform manages the state of your infrastructure. Make sure you have read/write permissions for the bucket, and keep the file safe. 
  - IMPORTANT: make sure to choose the same region for the S3 bucket and the backend

*Deploy the EC2 instance:*
- `cd` to the new directory.
- `export AWS_PROFILE=<your aws username>` to set the AWS profile to use (WARNING - otherwise will use default!)
- `aws configure` to Configure your AWS account through the AWS CLI
- Run `terraform init` to initialize the directory.
- Run `terraform apply` to create the EC2 instance.

*Access from command line:*
- Wait for your instance to finish initializing. (You can verify this in the console under "EC2")
- `ssh ubuntu@<ip of the new instance>`. This IP wil likely have been printed out to terminal from the apply step. If you reapply the IP may change, in which case you can find it in the console.

*Tear down:*
- Run `terraform destroy` to delete the EC2 instance. You will be billed until you do this, so **make sure to destroy when finished!**

### Outputs:

- Public IP of the EC2 instance
- AWS Instance ID

### Other Tips:

It can be helpful to use `terraform plan` to see what Terraform plans to do without committing to applying it yet.

Reach out on #terraforum on Slack if you have questions or comments!

#### Common Errors

- If ssh into the instance times out, make sure the instance is initialized. It typically takes a couple minutes.

-│ Error: Invalid provider configuration
│ 
│ Provider "registry.terraform.io/hashicorp/aws" requires explicit configuration. Add a provider block to the root module and configure the
│ provider's required arguments as described in the provider documentation.
│ 
╵

│ Error: No valid credential sources found
│ 
│   with provider["registry.terraform.io/hashicorp/aws"],
│   on <empty> line 0:
│   (source code not available)
│ 
│ Please see https://registry.terraform.io/providers/hashicorp/aws
│ for more information about providing credentials.
│ 
│ Error: failed to refresh cached credentials, no EC2 IMDS role found, operation error ec2imds: GetMetadata, exceeded maximum number of attempts, 3, request send failed, Get "http://169.254.169.254/latest/meta-data/iam/security-credentials/": dial tcp 169.254.169.254:80: connect: network is unreachable
│ 

> Solution: `export AWS_PROFILE`.
╷
│ Error: Invalid AWS Region: 
│ 
│   with provider["registry.terraform.io/hashicorp/aws"],
│   on <empty> line 0:
│   (source code not available)
│ 

> Solution: Make sure you have the correct AWS region for your AWS profile.

