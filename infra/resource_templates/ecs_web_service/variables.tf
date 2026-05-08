variable "project_code" {
  type = string
  description = "the codename of the project (e.g. ABC-001)"
}

variable "resource_prefix" {
  type = string
  description = "a prefix to use for all resources created (e.g. abc)"
}

variable "infrastructure_purpose" {
  type = string
  description = "state, briefly, what this infrastructure is for"
}

variable "bucket" {
  type = string
  description = "the name of the bucket"
}

variable "instance_type" {
  type = string
  description = "the instance type (e.g. t3a.small) to use to back the ECS cluster"
}

variable "domain_name" {
  type = string
  description = "the domain name under which to deploy (e.g. my-cool-app.com)"
}
