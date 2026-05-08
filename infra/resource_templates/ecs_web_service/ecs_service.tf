resource "aws_ecs_task_definition" "the_task_def" {
  family                   = "${var.resource_prefix}_task_def"

  network_mode             = "bridge"
  requires_compatibilities = ["EC2"]

  task_role_arn            = aws_iam_role.the_task_role.arn
  execution_role_arn       = aws_iam_role.the_task_role.arn

  skip_destroy = true

  container_definitions = jsonencode([
    {
      name              = "webapp"
      image             = "nginx:latest"
      essential         = true
      cpu               = 512    # 1vCPU = 1024
      memoryReservation = 1024   # MB
      portMappings = [
        {
          hostPort      = 0    # <-- 0 means pick an available ephemeral port
          containerPort = 80
          protocol      = "tcp"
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

resource "aws_ecs_service" "the_service" {
  name            = "${var.resource_prefix}_service"
  cluster         = aws_ecs_cluster.the_cluster.id
  task_definition = aws_ecs_task_definition.the_task_def.arn

  capacity_provider_strategy {
    capacity_provider = aws_ecs_capacity_provider.the_capacity_provider.name
    weight            = 1
    base              = 1
  }

  desired_count = 1

  deployment_maximum_percent = 200
  deployment_minimum_healthy_percent = 100

  load_balancer {
    target_group_arn = aws_lb_target_group.the_target_group.arn
    container_name   = "webapp"
    container_port   = 80
  }

  tags = {
    project_code = var.project_code
  }
}
