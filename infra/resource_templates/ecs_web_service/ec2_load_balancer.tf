resource "aws_lb" "the_alb" {
  name = "${var.resource_prefix}-load-balancer"

  load_balancer_type = "application"
  internal           = false

  security_groups = [aws_security_group.the_lb_security_group.id]

  subnets = local.selected_subnet_ids

  enable_deletion_protection = false   # <-- if true, then `terrafrom destroy` won't work

  tags = {
    project_code = var.project_code
  }
}

output "load_balancer_dns" {
  value = aws_lb.the_alb.dns_name
}

resource "aws_security_group" "the_lb_security_group" {
  name        = "${var.resource_prefix}_lb_security_group"
  description = "${var.project_code}: ${var.infrastructure_purpose}"

  vpc_id      = data.aws_vpc.the_vpc.id

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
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

resource "aws_lb_target_group" "the_target_group" {
  name     = "${var.resource_prefix}-tg"
  port     = 80
  protocol = "HTTP"
  vpc_id   = data.aws_vpc.the_vpc.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    unhealthy_threshold = 2
    timeout             = 5
    path                = "/"
    protocol            = "HTTP"
    interval            = 30
    matcher             = "200"
  }

  deregistration_delay = 10   # seconds

  tags = {
    project_code = var.project_code
  }
}

resource "aws_lb_listener" "the_port80_listener" {
  load_balancer_arn = aws_lb.the_alb.arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "redirect"
    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
      path        = "/#{path}"
      query       = "#{query}"
    }
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_lb_listener" "the_port443_listener" {
  load_balancer_arn = aws_lb.the_alb.arn
  port              = 443
  protocol          = "HTTPS"

  ssl_policy        = "ELBSecurityPolicy-TLS-1-2-2017-01"
  certificate_arn   = aws_acm_certificate.the_cert.arn

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.the_target_group.arn
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_lb_listener_rule" "redirect_to_www" {
  listener_arn = aws_lb_listener.the_port443_listener.arn
  priority     = 1

  action {
    type = "redirect"
    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
      host        = "www.${var.domain_name}"
      path        = "/#{path}"
      query       = "#{query}"
    }
  }

  condition {
    host_header {
      values = ["${var.domain_name}"]
    }
  }

  tags = {
    project_code = var.project_code
  }
}
