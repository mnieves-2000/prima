output "dynamodb_table_name" {
  description = "DynamoDB table name (set as DYNAMODB_TABLE in the app)."
  value       = aws_dynamodb_table.users.name
}

output "dynamodb_table_arn" {
  description = "DynamoDB table ARN."
  value       = aws_dynamodb_table.users.arn
}

output "s3_bucket_name" {
  description = "S3 bucket name (set as S3_BUCKET in the app)."
  value       = aws_s3_bucket.user_avatars.id
}

output "s3_bucket_arn" {
  description = "S3 bucket ARN."
  value       = aws_s3_bucket.user_avatars.arn
}

output "iam_role_arn" {
  description = "IAM role ARN — attach to the EC2 instance profile or ECS task role."
  value       = aws_iam_role.user_service.arn
}

output "iam_policy_arn" {
  description = "IAM managed policy ARN."
  value       = aws_iam_policy.user_service.arn
}

output "dev_access_key_id" {
  description = "AWS_ACCESS_KEY_ID for the dev IAM user (local / docker-compose usage)."
  value       = aws_iam_access_key.dev.id
  sensitive   = false
}

output "dev_secret_access_key" {
  description = "AWS_SECRET_ACCESS_KEY for the dev IAM user. Retrieve with: terraform output -raw dev_secret_access_key"
  value       = aws_iam_access_key.dev.secret
  sensitive   = true
}

output "dot_env" {
  description = "Ready-to-use .env block for the FastAPI app. Retrieve with: terraform output -raw dot_env"
  sensitive   = true
  value       = <<-EOT
    AWS_REGION=${var.aws_region}
    AWS_ACCESS_KEY_ID=${aws_iam_access_key.dev.id}
    AWS_SECRET_ACCESS_KEY=${aws_iam_access_key.dev.secret}
    AWS_ENDPOINT_URL=${var.aws_endpoint_url}
    DYNAMODB_TABLE=${aws_dynamodb_table.users.name}
    S3_BUCKET=${aws_s3_bucket.user_avatars.id}
    LOG_LEVEL=INFO
  EOT
}
