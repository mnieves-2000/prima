locals {
  common_tags = {
    Application = var.app_name
    Environment = var.environment
    ManagedBy   = "terraform"
  }
}

# ─── DynamoDB ────────────────────────────────────────────────────────────────

resource "aws_dynamodb_table" "users" {
  name         = var.dynamodb_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "email"

  attribute {
    name = "email"
    type = "S"
  }

  tags = local.common_tags
}

# ─── S3 ──────────────────────────────────────────────────────────────────────

resource "aws_s3_bucket" "user_avatars" {
  bucket = var.s3_bucket_name
  tags   = local.common_tags
}

# Lift the account-level "block all public access" defaults so that the
# bucket policy below can grant public reads on avatar objects.
resource "aws_s3_bucket_public_access_block" "user_avatars" {
  bucket = aws_s3_bucket.user_avatars.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

# Allow unauthenticated GET requests so that avatar URLs are directly
# accessible from a browser without pre-signed URL generation.
resource "aws_s3_bucket_policy" "user_avatars_public_read" {
  bucket = aws_s3_bucket.user_avatars.id

  # The public-access-block must be relaxed first, otherwise the policy
  # attachment will fail with a "BlockPublicPolicy" error.
  depends_on = [aws_s3_bucket_public_access_block.user_avatars]

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "PublicReadGetObject"
        Effect    = "Allow"
        Principal = "*"
        Action    = "s3:GetObject"
        Resource  = "${aws_s3_bucket.user_avatars.arn}/*"
      }
    ]
  })
}

# ─── IAM ─────────────────────────────────────────────────────────────────────

# Least-privilege policy granting exactly the operations the app performs.
data "aws_iam_policy_document" "user_service" {
  statement {
    sid    = "DynamoDBAccess"
    effect = "Allow"
    actions = [
      "dynamodb:Scan",
      "dynamodb:GetItem",
      "dynamodb:PutItem",
    ]
    resources = [aws_dynamodb_table.users.arn]
  }

  statement {
    sid    = "S3ObjectAccess"
    effect = "Allow"
    actions = [
      "s3:PutObject",
      "s3:GetObject",
      "s3:DeleteObject",
    ]
    resources = ["${aws_s3_bucket.user_avatars.arn}/*"]
  }

  statement {
    sid       = "S3BucketAccess"
    effect    = "Allow"
    actions   = ["s3:ListBucket"]
    resources = [aws_s3_bucket.user_avatars.arn]
  }
}

resource "aws_iam_policy" "user_service" {
  name        = "${var.app_name}-policy"
  description = "Least-privilege access for ${var.app_name} to its DynamoDB table and S3 bucket."
  policy      = data.aws_iam_policy_document.user_service.json
  tags        = local.common_tags
}

# ── Service role (for EC2 / ECS Fargate / Lambda running the FastAPI app) ──

data "aws_iam_policy_document" "assume_role" {
  statement {
    effect = "Allow"
    principals {
      type = "Service"
      identifiers = [
        "ec2.amazonaws.com",
        "ecs-tasks.amazonaws.com",
        "lambda.amazonaws.com",
      ]
    }
    actions = ["sts:AssumeRole"]
  }
}

resource "aws_iam_role" "user_service" {
  name               = "${var.app_name}-role"
  assume_role_policy = data.aws_iam_policy_document.assume_role.json
  tags               = local.common_tags
}

resource "aws_iam_role_policy_attachment" "user_service" {
  role       = aws_iam_role.user_service.name
  policy_arn = aws_iam_policy.user_service.arn
}

# ── IAM user + access keys (for local dev / docker-compose) ──────────────────
# On real AWS infrastructure (EC2/ECS), use the role above instead.

resource "aws_iam_user" "dev" {
  name = "${var.app_name}-dev"
  tags = local.common_tags
}

resource "aws_iam_user_policy_attachment" "dev" {
  user       = aws_iam_user.dev.name
  policy_arn = aws_iam_policy.user_service.arn
}

resource "aws_iam_access_key" "dev" {
  user = aws_iam_user.dev.name
}
