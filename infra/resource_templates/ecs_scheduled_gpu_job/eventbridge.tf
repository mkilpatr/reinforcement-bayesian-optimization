resource "aws_iam_role" "the_ecs_events_role" {
  name = "${var.resource_prefix}_events_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = "sts:AssumeRole",
        Effect = "Allow",
        Principal = {
          Service = "events.amazonaws.com"
        },
      },
    ],
  })

  tags = {
    project_code = var.project_code
  }
}

resource "aws_iam_role_policy" "the_ecs_events_policy" {
  name = "ecs_events_policy"
  role = aws_iam_role.the_ecs_events_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = [
          "ecs:RunTask",
        ],
        Resource = [
          aws_ecs_task_definition.the_task_def.arn,
        ],
        Effect = "Allow",
      },
      {
        Effect = "Allow",
        Action = "iam:PassRole",
        Resource = aws_iam_role.the_task_role.arn
      },
    ],
  })
}

resource "aws_cloudwatch_event_rule" "the_event_rule" {
  name = "${var.resource_prefix}-event-rule"

  # There are lots of ways to do the "schedule expression". A few examples below:
  schedule_expression = "cron(0 8 * * ? *)"   # <-- daily!
  #schedule_expression = "rate(4 minutes)"   # <-- every 4 minutes!

  tags = {
    project_code = var.project_code
  }
}

resource "aws_cloudwatch_event_target" "the_event_target" {
  rule      = aws_cloudwatch_event_rule.the_event_rule.name
  arn       = aws_ecs_cluster.the_cluster.arn
  role_arn  = aws_iam_role.the_ecs_events_role.arn

  ecs_target {
    task_count          = 1
    task_definition_arn = aws_ecs_task_definition.the_task_def.arn
  }
}
