variable "project_code" {
  type = string
  description = "the name of the project (e.g. ABC-001)"
}

variable "infrastructure_purpose" {
  type = string
  description = "state, breifly, what this infrastructure is for"
}

variable "bucket" {
  type = string
  description = "The name of the bucket"
}

variable "key_pair_name" {
  type = string
  description = "the name of your key pair that you created manaually"
}

variable "instance_type" {
  type = string
  description = "the instance type (e.g. t3a.small) to create"
}

variable "root_volume_gb" {
  type = number
  description = "the volume size (in GB) for create for your EC2 instance"
}
