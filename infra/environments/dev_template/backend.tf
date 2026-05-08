# Example fields for terraform backend. Change as needed.
# These specify the location of the tfstate file in S3.

terraform {
  backend "s3" {
    bucket = "kfai-terraform-state-2"
    key    = <mandatory: change this to a valid string ending in .tfstate>
    region = "us-east-2"
  }
}
