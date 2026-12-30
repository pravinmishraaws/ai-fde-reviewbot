# The client's app: one EC2 running the existing Docker Compose stack (MySQL, API, frontend).

data "aws_ssm_parameter" "al2023_arm64" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-arm64"
}

data "aws_ec2_managed_prefix_list" "cloudfront" {
  name = "com.amazonaws.global.cloudfront.origin-facing"
}

resource "aws_security_group" "app" {
  name        = "${local.name}-app-sg"
  description = "Book Review App: reachable only through CloudFront"
  vpc_id      = aws_vpc.main.id

  ingress {
    description     = "Frontend (3000) and API (3001) from CloudFront only"
    from_port       = 3000
    to_port         = 3001
    protocol        = "tcp"
    prefix_list_ids = [data.aws_ec2_managed_prefix_list.cloudfront.id]
  }

  egress {
    description = "Updates, Docker images, Git, AWS APIs"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "${local.name}-app-sg" }
}

# A fixed public IP, so CloudFront knows the server's address before the server exists.
resource "aws_eip" "app" {
  domain = "vpc"
  tags   = { Name = "${local.name}-app-ip" }
}

resource "aws_instance" "app" {
  ami                    = data.aws_ssm_parameter.al2023_arm64.value
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public_a.id
  vpc_security_group_ids = [aws_security_group.app.id]
  iam_instance_profile   = aws_iam_instance_profile.app.name

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
    encrypted   = true
  }

  metadata_options {
    http_tokens                 = "required" # IMDSv2 only
    http_put_response_hop_limit = 2          # lets the backend *container* use the instance role
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    region             = var.region
    repo_url           = var.app_repo_url
    repo_ref           = var.app_repo_ref
    bundle_s3_uri      = local.use_local_bundle ? "s3://${aws_s3_object.app[0].bucket}/${aws_s3_object.app[0].key}" : ""
    secret_id          = aws_secretsmanager_secret.agent_api_key.name
    site_domain        = aws_cloudfront_distribution.app.domain_name
    agent_runtime_name = var.agent_runtime_name
    app_secrets_id     = aws_secretsmanager_secret.app.name
  })
  user_data_replace_on_change = true

  # The reviews live in MySQL on this server's own disk, so a new server means an empty database.
  # Amazon publishes a new image every few weeks. Without this line, the next `terraform apply` would
  # replace the server for it. App changes and new keys go to the running server with update.sh.
  lifecycle {
    ignore_changes = [ami]
  }

  tags = { Name = "${local.name}-app" }

  depends_on = [aws_secretsmanager_secret_version.agent_api_key, aws_secretsmanager_secret_version.app]
}

resource "aws_eip_association" "app" {
  instance_id   = aws_instance.app.id
  allocation_id = aws_eip.app.id
}
