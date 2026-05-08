resource "aws_iam_role" "kungfu_role" {
  name = "kungfu_dev_ec2_role_${var.ec2_instance_name}"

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

  tags = merge(
    var.tags,
    {
      Contractor = "KungFu.AI",
    },
  )
}

resource "aws_iam_instance_profile" "kungfu_instance_profile" {
  name = "kungfu_dev_ec2_role_ec2_profile_${var.ec2_instance_name}"
  role = aws_iam_role.kungfu_role.name
  tags = merge(
    var.tags,
    {
      Contractor = "KungFu.AI",
    },
  )
}

resource "aws_iam_role_policy" "kungfu_role_policy" {
  name = "kungfu_dev_ec2_role_policy_${var.ec2_instance_name}"
  role = aws_iam_role.kungfu_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Action = [
          "s3:*",
        ],
        Resource = [
          "${data.aws_s3_bucket.kungfu_bucket.arn}",
          "${data.aws_s3_bucket.kungfu_bucket.arn}/*",
        ],
        Effect = "Allow"
      }
    ]
  })
}
