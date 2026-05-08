resource "aws_iam_role" "kungfu_role" {
  name = "role-${random_id.random_suffix.hex}"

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

resource "aws_iam_instance_profile" "kungfu_instance_profile" {
  name = "instance-profile-${random_id.random_suffix.hex}"
  role = aws_iam_role.kungfu_role.name
  tags = {
    project_code = var.project_code
  }
}

resource "aws_iam_role_policy" "kungfu_role_policy_for_s3" {
  name = "s3_access"
  role = aws_iam_role.kungfu_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = [
          "s3:*",
        ],
        Resource = [
          "${aws_s3_bucket.kungfu_bucket.arn}",
          "${aws_s3_bucket.kungfu_bucket.arn}/*",
        ],
        Effect = "Allow"
      }
    ]
  })
}
