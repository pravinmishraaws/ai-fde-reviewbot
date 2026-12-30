# Until the course repo is on GitHub, ship the app from this laptop: zip it, upload it to a
# private bucket, and let the EC2 instance download it. Set app_repo_url to use git clone instead.

locals {
  use_local_bundle = var.app_repo_url == ""
}

data "archive_file" "app" {
  count       = local.use_local_bundle ? 1 : 0
  type        = "zip"
  source_dir  = "${path.module}/.."
  output_path = "${path.module}/.build/app.zip"

  # Only what docker compose needs: backend/, frontend/ and docker-compose.yml
  excludes = [
    "agent/**", "agentcore/**", "infra/**", "ansible/**", ".claude/**", ".git/**",
    "**/node_modules/**", "**/.next/**", "**/*.sqlite", "**/.DS_Store", ".env", "**/.env", "docker-compose.override.yml", "*.md", "*.yaml",
  ]
}

resource "aws_s3_bucket" "artifacts" {
  count         = local.use_local_bundle ? 1 : 0
  bucket        = "${local.name}-artifacts-${local.account_id}"
  force_destroy = true # teardown deletes the bundle too
}

resource "aws_s3_bucket_public_access_block" "artifacts" {
  count                   = local.use_local_bundle ? 1 : 0
  bucket                  = aws_s3_bucket.artifacts[0].id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_object" "app" {
  count  = local.use_local_bundle ? 1 : 0
  bucket = aws_s3_bucket.artifacts[0].id
  key    = "app.zip" # a fixed name: new code must not replace the server and its database
  source = data.archive_file.app[0].output_path
  etag   = data.archive_file.app[0].output_md5
}
