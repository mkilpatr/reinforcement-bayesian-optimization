resource "aws_ecs_cluster" "the_cluster" {
  name = "${var.resource_prefix}_cluster"

  tags = {
    project_code = var.project_code
  }
}

resource "aws_ecs_capacity_provider" "the_capacity_provider" {
  name = "${var.resource_prefix}_capacity_provider"

  auto_scaling_group_provider {
    auto_scaling_group_arn = aws_autoscaling_group.the_scaling_group.arn

    managed_scaling {
      status = "ENABLED"
      target_capacity = 100   # target utilization in range [1, 100]
      minimum_scaling_step_size = 1
      maximum_scaling_step_size = 1
    }

    managed_termination_protection = "ENABLED"
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_ecs_cluster_capacity_providers" "capacity_provider_connection" {
  cluster_name = aws_ecs_cluster.the_cluster.name

  capacity_providers = [
    aws_ecs_capacity_provider.the_capacity_provider.name,
  ]

  default_capacity_provider_strategy {
    capacity_provider = aws_ecs_capacity_provider.the_capacity_provider.name
    weight            = 1
    base              = 1
  }
}
