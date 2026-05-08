terraform {
  backend "s3" {
  }
}

provider "aws" {
  #region = "us-west-2"   <-- leaving blank will require you set the AWS_REGION env var
}

data "aws_region" "current" {}   # <-- query which region was chosen

# This is important for avoiding name conflicts.
# Use it to append a random id to resources you create.
resource "random_id" "random_suffix" {
  byte_length = 4
}
