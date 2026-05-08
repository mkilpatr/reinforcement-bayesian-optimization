data "aws_ssm_parameter" "the_ami" {
  name = "/aws/service/ecs/optimized-ami/amazon-linux-2/gpu/recommended"
}

output "ami_id" {
  value = jsondecode(data.aws_ssm_parameter.the_ami.insecure_value).image_id
}
output "ami_name" {
  value = jsondecode(data.aws_ssm_parameter.the_ami.insecure_value).image_name
}

resource "aws_launch_template" "the_launch_template" {
  name          = "${var.resource_prefix}_launch_template"
  image_id      = jsondecode(data.aws_ssm_parameter.the_ami.insecure_value).image_id
  instance_type = var.instance_type

  user_data = base64encode(<<-EOF
                #!/bin/bash
                echo ECS_CLUSTER=${aws_ecs_cluster.the_cluster.name} >> /etc/ecs/ecs.config
                EOF
  )

  iam_instance_profile {
    name = aws_iam_instance_profile.ec2_instance_profile.name
  }

  vpc_security_group_ids = [aws_security_group.the_ec2_security_group.id]

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_autoscaling_group" "the_scaling_group" {
  name = "${var.resource_prefix}_scaling_group"

  min_size = 0
  max_size = 1
  #desired_capacity = 0   # <-- not specifying so that it doesn't conflict on second apply if auto-scaling already happened

  protect_from_scale_in = true

  vpc_zone_identifier = local.selected_subnet_ids

  mixed_instances_policy {
    launch_template {
      launch_template_specification {
        launch_template_id = aws_launch_template.the_launch_template.id
        version = "$Latest"
      }
      #override {
      #  instance_type = "t2.micro"
      #}
    }
  }

  tag {
    key                 = "Name"
    value               = "${var.resource_prefix}_container_instance"
    propagate_at_launch = true
  }

  tag {
    key                 = "project_code"
    value               = var.project_code
    propagate_at_launch = true
  }

  tag {
    key                 = "AmazonECSManaged"
    value               = ""
    propagate_at_launch = true
  }
}

resource "aws_security_group" "the_ec2_security_group" {
  name        = "${var.resource_prefix}_ec2_security_group"
  description = "${var.project_code}: ${var.infrastructure_purpose}"

  vpc_id      = data.aws_vpc.the_vpc.id

  ingress {
    description = "from-lb"
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    security_groups = [aws_security_group.the_lb_security_group.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"  # -1 indicates all protocols
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    project_code = var.project_code
  }
}
