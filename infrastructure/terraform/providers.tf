terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region

  # Pass null when empty so Terraform falls back to the default credential chain
  # (env vars, ~/.aws/credentials, EC2 instance profile, etc.)
  access_key = var.aws_access_key_id != "" ? var.aws_access_key_id : null
  secret_key = var.aws_secret_access_key != "" ? var.aws_secret_access_key : null

  # When aws_endpoint_url is set, route all API calls to LocalStack instead of AWS.
  dynamic "endpoints" {
    for_each = var.aws_endpoint_url != "" ? [var.aws_endpoint_url] : []
    content {
      dynamodb = endpoints.value
      s3       = endpoints.value
      iam      = endpoints.value
      sts      = endpoints.value
    }
  }

  # LocalStack does not validate real credentials or return real account metadata.
  skip_credentials_validation = var.aws_endpoint_url != ""
  skip_requesting_account_id  = var.aws_endpoint_url != ""
  skip_metadata_api_check     = var.aws_endpoint_url != ""

  # LocalStack requires path-style S3 URLs (e.g. http://localhost:5566/bucket)
  # instead of virtual-hosted-style (bucket.s3.amazonaws.com).
  s3_use_path_style = var.aws_endpoint_url != ""
}
