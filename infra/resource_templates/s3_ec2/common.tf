terraform {
  backend "s3" {}
}

provider "aws" {
}

# This is important for avoiding name conflicts.
# Use it to append a random id to resources you create.
resource "random_id" "random_suffix" {
  byte_length = 4
}
