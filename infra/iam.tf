locals {
  model_profile_arn = "arn:aws:bedrock:${var.region}:${local.account_id}:inference-profile/${var.bedrock_model_id}"
  # An "eu." inference profile routes requests to several EU regions, so allow the model in all of them.
  model_arn   = "arn:aws:bedrock:eu-*::foundation-model/${replace(var.bedrock_model_id, "eu.", "")}"
  runtime_arn = "arn:aws:bedrock-agentcore:${var.region}:${local.account_id}:runtime/${var.agent_runtime_name}-*"
}

# ---------------------------------------------------------------------------
# 1. The AgentCore Runtime's execution role: what ReviewBot itself may do.
#    Invoke ONE model, read ONE secret, write its own logs and traces. Nothing else.
# ---------------------------------------------------------------------------
resource "aws_iam_role" "agent_runtime" {
  name = "${local.name}-agent-runtime-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "bedrock-agentcore.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = {
        StringEquals = { "aws:SourceAccount" = local.account_id }
        ArnLike      = { "aws:SourceArn" = "arn:aws:bedrock-agentcore:${var.region}:${local.account_id}:*" }
      }
    }]
  })
}

resource "aws_iam_role_policy" "agent_runtime" {
  name = "${local.name}-agent-runtime"
  role = aws_iam_role.agent_runtime.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "InvokeOneModel"
        Effect   = "Allow"
        Action   = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"]
        Resource = [local.model_profile_arn, local.model_arn]
      },
      {
        Sid      = "ReadTheAgentKey"
        Effect   = "Allow"
        Action   = "secretsmanager:GetSecretValue"
        Resource = aws_secretsmanager_secret.agent_api_key.arn
      },
      {
        Sid      = "Logs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"]
        Resource = "arn:aws:logs:${var.region}:${local.account_id}:log-group:/aws/bedrock-agentcore/runtimes/*"
      },
      {
        Sid      = "LogGroupsList"
        Effect   = "Allow"
        Action   = "logs:DescribeLogGroups"
        Resource = "arn:aws:logs:${var.region}:${local.account_id}:log-group:*"
      },
      {
        Sid      = "Traces"
        Effect   = "Allow"
        Action   = ["xray:PutTraceSegments", "xray:PutTelemetryRecords", "xray:GetSamplingRules", "xray:GetSamplingTargets"]
        Resource = "*"
      },
      {
        Sid       = "Metrics"
        Effect    = "Allow"
        Action    = "cloudwatch:PutMetricData"
        Resource  = "*"
        Condition = { StringEquals = { "cloudwatch:namespace" = "bedrock-agentcore" } }
      },
      {
        Sid    = "WorkloadIdentity"
        Effect = "Allow"
        Action = [
          "bedrock-agentcore:GetWorkloadAccessToken",
          "bedrock-agentcore:GetWorkloadAccessTokenForJWT",
          "bedrock-agentcore:GetWorkloadAccessTokenForUserId",
        ]
        Resource = [
          "arn:aws:bedrock-agentcore:${var.region}:${local.account_id}:workload-identity-directory/default",
          "arn:aws:bedrock-agentcore:${var.region}:${local.account_id}:workload-identity-directory/default/workload-identity/*",
        ]
      },
    ]
  })
}

# ---------------------------------------------------------------------------
# 2. The EC2 instance role: what the Book Review App may do.
#    Read the agent key and the app's own secrets, start ReviewBot, and let us in via Session Manager (no SSH).
# ---------------------------------------------------------------------------
resource "aws_iam_role" "app" {
  name = "${local.name}-app-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "app_ssm" {
  role       = aws_iam_role.app.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy" "app" {
  name = "${local.name}-app"
  role = aws_iam_role.app.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "ReadTheAgentKeyAndTheAppSecrets"
        Effect   = "Allow"
        Action   = "secretsmanager:GetSecretValue"
        Resource = [aws_secretsmanager_secret.agent_api_key.arn, aws_secretsmanager_secret.app.arn]
      },
      {
        Sid      = "StartReviewBot"
        Effect   = "Allow"
        Action   = "bedrock-agentcore:InvokeAgentRuntime"
        Resource = [local.runtime_arn, "${local.runtime_arn}/runtime-endpoint/*"]
      },
      {
        Sid      = "FindReviewBot"
        Effect   = "Allow"
        Action   = "bedrock-agentcore:ListAgentRuntimes"
        Resource = "*"
      },
    ]
  })
}

resource "aws_iam_role_policy" "app_bundle" {
  count = local.use_local_bundle ? 1 : 0
  name  = "${local.name}-app-bundle"
  role  = aws_iam_role.app.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "DownloadTheAppBundle"
      Effect   = "Allow"
      Action   = "s3:GetObject"
      Resource = "${aws_s3_bucket.artifacts[0].arn}/*"
    }]
  })
}

resource "aws_iam_instance_profile" "app" {
  name = "${local.name}-app-profile"
  role = aws_iam_role.app.name
}
