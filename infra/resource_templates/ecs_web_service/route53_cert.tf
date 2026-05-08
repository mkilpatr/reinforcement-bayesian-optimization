data "aws_route53_zone" "the_zone" {
  name = "${var.domain_name}."
}

resource "aws_acm_certificate" "the_cert" {
  domain_name       = "${var.domain_name}"
  validation_method = "DNS"

  subject_alternative_names = [
    "www.${var.domain_name}",
  ]

  lifecycle {
    create_before_destroy = true
  }

  tags = {
    project_code = var.project_code
  }
}

resource "aws_route53_record" "the_cert_validation" {
  for_each = {
    for dvo in aws_acm_certificate.the_cert.domain_validation_options : dvo.domain_name => {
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

resource "aws_acm_certificate_validation" "the_cert_validation" {
  certificate_arn         = aws_acm_certificate.the_cert.arn
  validation_record_fqdns = [for record in aws_route53_record.the_cert_validation : record.fqdn]
}

resource "aws_route53_record" "the_alb_record_root" {
  zone_id = data.aws_route53_zone.the_zone.id
  name    = "${var.domain_name}"
  type    = "A"

  alias {
    name                   = aws_lb.the_alb.dns_name
    zone_id                = aws_lb.the_alb.zone_id
    evaluate_target_health = true
  }
}

resource "aws_route53_record" "the_alb_record_www" {
  zone_id = data.aws_route53_zone.the_zone.id
  name    = "www.${var.domain_name}"
  type    = "A"

  alias {
    name                   = aws_lb.the_alb.dns_name
    zone_id                = aws_lb.the_alb.zone_id
    evaluate_target_health = true
  }
}
