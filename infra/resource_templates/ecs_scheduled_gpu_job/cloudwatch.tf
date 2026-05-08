resource "aws_cloudwatch_log_group" "the_ecs_task_logs" {
  name = "/ecs/${var.resource_prefix}_log_group"

  retention_in_days = 365

  tags = {
    project_code = var.project_code
  }
}
