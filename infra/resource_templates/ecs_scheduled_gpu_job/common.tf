terraform {
  backend "s3" {
  }
}

provider "aws" {
  #region = "us-west-2"   <-- leaving blank will require you set the AWS_REGION env var
}

data "aws_region" "current" {}   # <-- query which region was chosen

# We suggest you create your secrets *manually* so that they don't leak
# into the terrafrom logs. Then just declare below that the secret is
# pre-existing.
#data "aws_secretsmanager_secret" "existing_secret" {
#  name = "<the-name-of-your-preexisting-secret>"
#}

# This is important for avoiding name conflicts.
# Use it to append a random id to resources you create.
resource "random_id" "random_suffix" {
  byte_length = 4
}
