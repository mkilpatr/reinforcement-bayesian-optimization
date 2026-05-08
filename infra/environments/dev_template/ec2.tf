
data "aws_vpc" "kungfu_vpc" {
  # EC2 instance will be on the default VPC.
  default = true
}

# Get latest Ubuntu Linux Distro 22.04 AMI
data "aws_ami" "kungfu_cpu_ami" {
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

data "aws_ami" "kungfu_gpu_ami" {
  most_recent = true
  owners      = ["amazon"]
  filter {
    name   = "name"
    values = ["Deep Learning * Nvidia Driver GPU AMI (Ubuntu 22.04) *"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

resource "aws_instance" "kungfu_dev" {
  ami           = var.instance_type == "cpu" ? data.aws_ami.kungfu_cpu_ami.id : data.aws_ami.kungfu_gpu_ami.id
  instance_type = var.instance_type == "gpu_beefy" ? "g4dn.12xlarge" : var.instance_type == "gpu" ? "g4dn.2xlarge" : "t3.2xlarge"
  iam_instance_profile = aws_iam_instance_profile.kungfu_instance_profile.name

  root_block_device {
    volume_size = var.disk_size_gb
  }

  vpc_security_group_ids = [
    resource.aws_security_group.kungfu_sg.id
  ]

  tags = merge(
    var.tags,
    {
      Name = "${var.ec2_instance_name}-${formatdate("YYYYMMDDHHmmss", timestamp())}",
      Contractor = "KungFu.AI",
    }
  )

  user_data = <<-EOF
              #!/bin/bash

              # Install mountpoint-s3 (https://github.com/awslabs/mountpoint-s3)
              apt-get update
              wget https://s3.amazonaws.com/mountpoint-s3-release/latest/x86_64/mount-s3.deb
              apt-get install -y ./mount-s3.deb
              ## Make the directory to mount to.
              mkdir /mnt/s3 && chown ubuntu /mnt/s3 && chmod 775 /mnt/s3

              cat << ENDOFSERVICE > /etc/systemd/system/mount-s3.service
              [Unit]
              Description=Remount S3 on Reboot
              Wants=network.target
              AssertPathIsDirectory=/mnt/s3

              [Service]
              Type=forking
              User=ubuntu
              Group=ubuntu
              ExecStart=/usr/bin/mount-s3 ${var.s3_bucket_name} /mnt/s3
              ExecStop=/usr/bin/fusermount -u /mnt/s3

              [Install]
              WantedBy=remote-fs.target
              ENDOFSERVICE

              systemctl enable mount-s3.service
              systemctl start mount-s3.service

              # Add authorized SSH keys
              ## Do this last so that everything is set up upon login.
              ${join("", formatlist("printf '%%s' '%s' >> /home/ubuntu/.ssh/authorized_keys\n", var.public_keys))}
              chmod 600 /home/ubuntu/.ssh/authorized_keys
              chown ubuntu:ubuntu /home/ubuntu/.ssh/authorized_keys

              EOF
}

output "public_ip" {
  value = aws_instance.kungfu_dev.public_ip
}

output "instance_id" {
  value = aws_instance.kungfu_dev.id
  description = "The ID of the EC2 instance. Use this to start & stop it over the weekends."
}
