resource "aws_cognito_user_pool" "the_user_pool" {
  name = "${var.resource_prefix}-user-pool"

  admin_create_user_config {
    allow_admin_create_user_only = true
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_cognito_user_pool_client" "the_user_pool_client" {
  name            = "${var.resource_prefix}-user-pool-client"
  user_pool_id    = aws_cognito_user_pool.the_user_pool.id
  generate_secret = true
  callback_urls                = ["https://www.${var.domain_name}/oauth2/idpresponse"]
  logout_urls                  = ["https://www.${var.domain_name}"]
  allowed_oauth_flows          = ["code"]
  allowed_oauth_scopes         = ["openid"]
  supported_identity_providers = ["COGNITO"]
  allowed_oauth_flows_user_pool_client = true
}

resource "aws_cognito_user_pool_domain" "the_domain" {
  domain          = "auth.${var.domain_name}"
  user_pool_id    = aws_cognito_user_pool.the_user_pool.id
  certificate_arn = aws_acm_certificate.the_cognito_cert.arn
}

resource "aws_lb_listener_rule" "the_authentication" {
  listener_arn = aws_lb_listener.the_port443_listener.arn
  priority     = 100

  action {
    type = "authenticate-cognito"
    authenticate_cognito {
      user_pool_arn = aws_cognito_user_pool.the_user_pool.arn
      user_pool_client_id = aws_cognito_user_pool_client.the_user_pool_client.id
      user_pool_domain = aws_cognito_user_pool_domain.the_domain.domain
    }
  }

  # Specify the conditions for the rule. E.g., based on path-pattern, host-header, etc.
  condition {
    path_pattern {
      values = ["/*"]
    }
  }

  # Define the next action, typically forwarding to a target group for your application.
  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.the_target_group.arn
  }

  tags = {
    project_code = var.project_code
  }
}

provider "aws" {
  alias = "aws-for-cognito-cert"
  region = "us-east-1"   # <-- cognito certificates must be in this region!
}

resource "aws_acm_certificate" "the_cognito_cert" {
  domain_name       = "auth.${var.domain_name}"
  validation_method = "DNS"

  provider = aws.aws-for-cognito-cert

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_route53_record" "the_cognito_cert_validation" {
  for_each = {
    for dvo in aws_acm_certificate.the_cognito_cert.domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  }

  zone_id = data.aws_route53_zone.the_zone.zone_id
  name    = each.value.name
  type    = each.value.type
  records = [each.value.record]
  ttl     = 60
}

resource "aws_route53_record" "cognito_dns" {
  name    = aws_cognito_user_pool_domain.the_domain.domain
  type    = "A"
  zone_id = data.aws_route53_zone.the_zone.zone_id
  alias {
    evaluate_target_health = false
    name    = aws_cognito_user_pool_domain.the_domain.cloudfront_distribution
    zone_id = aws_cognito_user_pool_domain.the_domain.cloudfront_distribution_zone_id
  }
}

resource "aws_acm_certificate_validation" "the_cognito_cert_validation" {
  certificate_arn         = aws_acm_certificate.the_cognito_cert.arn
  validation_record_fqdns = [for record in aws_route53_record.the_cognito_cert_validation : record.fqdn]
  provider = aws.aws-for-cognito-cert
}
