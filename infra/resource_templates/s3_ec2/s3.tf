resource "aws_s3_bucket" "kungfu_bucket" {
  bucket = "${var.bucket}-${random_id.random_suffix.hex}"
  tags = {
    project_code = var.project_code
  }
}

output "bucket_name" {
  value = aws_s3_bucket.kungfu_bucket.bucket
}
