resource "aws_iam_role" "the_ec2_instance_role" {
  name = "${var.resource_prefix}_ec2_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = "sts:AssumeRole",
        Effect = "Allow",
        Principal = {
          Service = "ec2.amazonaws.com"
        },
      },
    ]
  })

  tags = {
    project_code = var.project_code
  }
}

# This policy is created and managed by AWS:
data "aws_iam_policy" "existing_ecs_container_service_policy" {
  name = "AmazonEC2ContainerServiceforEC2Role"
}

resource "aws_iam_role_policy_attachment" "attach_policy_container_service" {
  role       = aws_iam_role.the_ec2_instance_role.name
  policy_arn = data.aws_iam_policy.existing_ecs_container_service_policy.arn
}

resource "aws_iam_instance_profile" "ec2_instance_profile" {
  name = "${var.resource_prefix}_ec2_instance_profile"
  role = aws_iam_role.the_ec2_instance_role.name

  tags = {
    project_code = var.project_code
  }
}

resource "aws_iam_role" "the_task_role" {
  name = "${var.resource_prefix}_task_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = "sts:AssumeRole",
        Effect = "Allow",
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        },
      },
    ]
  })

  tags = {
    project_code = var.project_code
  }
}

resource "aws_iam_role_policy" "role_policy_for_s3" {
  name = "s3_access"
  role = aws_iam_role.the_task_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = [
          "s3:*",
        ],
        Resource = [
          "${aws_s3_bucket.the_bucket.arn}",
          "${aws_s3_bucket.the_bucket.arn}/*",
        ],
        Effect = "Allow"
      }
    ]
  })
}

# This policy is created and managed by AWS:
data "aws_iam_policy" "existing_ecs_task_execution_policy" {
  name = "AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role_policy_attachment" "attach_policy_task_execution" {
  role       = aws_iam_role.the_task_role.name
  policy_arn = data.aws_iam_policy.existing_ecs_task_execution_policy.arn
}

resource "aws_iam_role_policy" "role_policy_for_secrets_manager" {
  name = "secrets_manager_access"
  role = aws_iam_role.the_task_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = [
          "secretsmanager:GetSecretValue",
        ],
        Resource = [
          data.aws_secretsmanager_secret.existing_secret.arn,
        ],
        Effect = "Allow"
      }
    ]
  })
}
