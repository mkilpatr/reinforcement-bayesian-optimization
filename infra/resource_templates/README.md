This folder contains templates for provisioning cloud resources using infrastructure as code (e.g. Terraform, Pulumi).

## Quickstart

To use a template, for example `provisioning/s3_ec2`, copy the folder to your project directory `<project root>/provisioning/s3_ec2`. Then read the README contained therein, and make changes as needed for your particular project.

# Templates

The following are templates that are ready-for-use:

| Folder Name                                        | Brief Description       |
| -------------------------------------------------- | ----------------------- |
| [./s3_ec2](./s3_ec2)                               | Create the most basic infrastructure: an EC2 instance with permission to read/write to an S3 bucket |
| [./ecs_web_service](./ecs_web_service)             | An advanced set of infrastructure for deploying a scalable web service with ECS, backed by EC2, behind a load balancer, with SSL certs and user authentication [recorded presentation](https://drive.google.com/file/d/1_DW90vppg_eA0q4tQ0pxk_YClUfyMQDA/view) |
| [./ecs_scheduled_gpu_job](./ecs_scheduled_gpu_job) | A cost-conscious infrastructure to run GPU jobs on EC2 instances that auto-scale as needed (they even scaling down to _zero_ when there are no jobs) [recorded presentation](https://drive.google.com/file/d/1_DW90vppg_eA0q4tQ0pxk_YClUfyMQDA/view) |

## Other Resources

Refer to [terraform-demo](https://github.com/kungfuai/terraform-demo) for other examples of how to use Terraform to provision cloud resources.
