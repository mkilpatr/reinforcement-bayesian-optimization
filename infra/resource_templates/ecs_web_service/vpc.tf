data "aws_vpc" "the_vpc" {
  default = true
}

data "aws_subnets" "all_subnets" {
  filter {
    name = "vpc-id"
    values = [data.aws_vpc.the_vpc.id]
  }
}

# We only need two subnets for the ALB. More than that would be silly for
# most applications.
locals {
  selected_subnet_ids = slice(sort(data.aws_subnets.all_subnets.ids), 0, 2)
}

output "vpc_subnets" {
  value = local.selected_subnet_ids
}
