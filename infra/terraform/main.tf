# Terraform IaC placeholder (cloud-agnostic)
# Provision Railway-connected resources or AWS free-tier EC2 + S3 later.

terraform {
  required_version = ">= 1.5"
}

# Example: local dev does not require Terraform.
# Uncomment and configure when deploying to AWS:
#
# provider "aws" {
#   region = var.aws_region
# }
#
# resource "aws_instance" "quant_backend" {
#   ami           = var.ami_id
#   instance_type = "t3.micro"
# }