data "aws_vpc" "kungfu_vpc" {
  # EC2 instance will be on the default VPC.
  default = true
}

# Get latest Ubuntu Linux Disco 22.04 AMI
data "aws_ami" "ubuntu2204" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-*-22.04-amd64-server-*"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

resource "aws_instance" "kungfu_dev" {
  ami           = data.aws_ami.ubuntu2204.id
  instance_type = var.instance_type

  iam_instance_profile = aws_iam_instance_profile.kungfu_instance_profile.name

  key_name = var.key_pair_name

  root_block_device {
    volume_size = var.root_volume_gb
  }

  vpc_security_group_ids = [
    aws_security_group.kungfu_security_group.id,
  ]

  tags = {
    project_code = var.project_code
    Name = "${var.project_code}: ${var.infrastructure_purpose}"
  }
}

resource "aws_security_group" "kungfu_security_group" {
  name        = "security-group-${random_id.random_suffix.hex}"
  description = "${var.project_code}: ${var.infrastructure_purpose}"

  vpc_id      = data.aws_vpc.kungfu_vpc.id

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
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

output "public_ip" {
  value = aws_instance.kungfu_dev.public_ip
}
