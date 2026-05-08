data "aws_vpc" "the_vpc" {
  default = true
}

data "aws_subnets" "all_subnets" {
  filter {
    name = "vpc-id"
    values = [data.aws_vpc.the_vpc.id]
  }
}

# We'll keep all subnets that are available to maximize the change that
# a GPU instance can be provisioned.
locals {
  selected_subnet_ids = sort(data.aws_subnets.all_subnets.ids)
}

output "vpc_subnets" {
  value = local.selected_subnet_ids
}
