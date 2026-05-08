resource "aws_ecs_task_definition" "the_task_def" {
  family                   = "${var.resource_prefix}_task_def"

  network_mode             = "bridge"
  requires_compatibilities = ["EC2"]

  task_role_arn            = aws_iam_role.the_task_role.arn
  execution_role_arn       = aws_iam_role.the_task_role.arn

  skip_destroy = true

  container_definitions = jsonencode([
    {
      name              = "gpu_cruncher"
      image             = "pytorch/pytorch:2.0.1-cuda11.7-cudnn8-runtime"
      command           = [
        "/bin/bash",
        "-c",
        "apt update && apt install wget -y && pip install boto3 && wget https://gist.githubusercontent.com/rhenningkf/aeaf5ff3da17ba11007f0069d47555fb/raw/79546afaab2a29d684a1607d4efcc7c1bebd2ae9/upload_s3_test.py && nvidia-smi | python upload_s3_test.py"
      ]
      essential         = true
      cpu               = 1024   # 1vCPU = 1024
      memoryReservation = 2048   # MB
      resourceRequirements = [
        {
          type  = "GPU"
          value = "1"
        }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        secretOptions = null
        options = {
          awslogs-group = "/ecs/${var.resource_prefix}_log_group"
          awslogs-region = data.aws_region.current.name
          awslogs-stream-prefix = "ecs"
        }
      }
      #secrets = [
      #  {
      #    name      = "MY_SECRET_KEY"   # <-- environment var name to show inside container
      #    valueFrom = "${data.aws_secretsmanager_secret.existing_secret.arn}:MY_SECRET_KEY::"
      #  },
      #]
      environment = [
        {
          name = "AWS_REGION"
          value = data.aws_region.current.name
        },
        {
          name = "BUCKET_NAME"
          value = aws_s3_bucket.the_bucket.bucket
        },
      ]
    }
  ])

  tags = {
    project_code = var.project_code
  }
}
