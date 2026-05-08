data "aws_s3_bucket" "kungfu_bucket" {
    bucket = var.s3_bucket_name
}
