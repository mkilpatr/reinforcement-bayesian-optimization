
# Storage params
variable "s3_bucket_name" {
    type = string
    description = "This bucket will be mounted to the disk, to be used as a filesystem. IMPORTANT: make sure this region matches the one in backend.tf"
}

# Instance params
variable "ec2_instance_name" {
    type = string
    description = "The name of the EC2 instance."
}

variable "tags" {
    type = map(string)
    description = "A list of tags to apply to the EC2 instance."
    default = {
        Environment = "dev"
    }
}

variable "public_keys" {
    type = list(string)
    description = "A list of public keys to add to ec2-user .ssh/authorized_keys."
}

variable "instance_type" {
    type = string
    description = "The nickname for the type of EC2 instance to create. cpu = t3.2xlarge ($240 / mo.); gpu = g4dn.2xlarge (1 GPU, $600 / mo.) ; gpu_beefy = g4dn.12xlarge (4 GPUs, $2800 / mo.) - Details: https://aws.amazon.com/ec2/instance-types/g4/"
    default = "cpu"

  validation {
    condition = contains(["cpu", "gpu", "gpu_beefy"], var.instance_type)
    error_message = "The instance_type value must be one of: cpu, gpu, gpu_beefy."
  }
}

variable "disk_size_gb" {
    type = number
    description = "The size of the root volume in GB."
    default = 100 # Must be at least 65GB if using GPU instance.
}
