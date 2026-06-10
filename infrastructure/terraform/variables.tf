variable "aws_region" {
  description = "AWS region where resources are created."
  type        = string
  default     = "us-east-1"
}

variable "aws_access_key_id" {
  description = "AWS access key ID. Leave empty to use the default credential chain (env vars, ~/.aws/credentials, instance profile). Use 'test' for LocalStack."
  type        = string
  default     = ""
  sensitive   = true
}

variable "aws_secret_access_key" {
  description = "AWS secret access key. Leave empty to use the default credential chain. Use 'test' for LocalStack."
  type        = string
  default     = ""
  sensitive   = true
}

variable "aws_endpoint_url" {
  description = "Custom AWS endpoint URL. Set to the LocalStack URL (e.g. http://localhost:5566) to target LocalStack. Leave empty to target real AWS."
  type        = string
  default     = ""
}

variable "dynamodb_table_name" {
  description = "Name of the DynamoDB table that stores user records."
  type        = string
  default     = "users"
}

variable "s3_bucket_name" {
  description = "Name of the S3 bucket for user avatars. Must be globally unique on real AWS."
  type        = string
  default     = "user-avatars"
}

variable "app_name" {
  description = "Application name used as a name prefix for IAM resources and tags."
  type        = string
  default     = "user-service"
}

variable "environment" {
  description = "Deployment environment label (e.g. local, dev, staging, prod). Used only for tagging."
  type        = string
  default     = "local"
}
