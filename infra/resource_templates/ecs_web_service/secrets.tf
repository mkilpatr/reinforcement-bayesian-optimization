# We suggest you create your secrets *manually* so that they don't leak
# into the terrafrom logs. Then just declare below that the secret is
# pre-existing.
#data "aws_secretsmanager_secret" "existing_secret" {
#  name = "<the-name-of-your-preexisting-secret>"
#}

#resource "aws_iam_role_policy" "role_policy_for_secrets_manager" {
#  name = "secrets_manager_access"
#  role = aws_iam_role.the_task_role.id
#
#  policy = jsonencode({
#    Version = "2012-10-17",
#    Statement = [
#      {
#        Action = [
#          "secretsmanager:GetSecretValue",
#        ],
#        Resource = [
#          data.aws_secretsmanager_secret.existing_secret.arn,
#        ],
#        Effect = "Allow"
#      }
#    ]
#  })
#}
