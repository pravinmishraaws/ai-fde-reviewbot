output "site_url" {
  description = "The Book Review App (log in as mod@example.com / moderator123 for /moderation)"
  value       = "https://${aws_cloudfront_distribution.app.domain_name}"
}

output "api_url" {
  description = "BOOKREVIEW_API_URL for ReviewBot"
  value       = "https://${aws_cloudfront_distribution.app.domain_name}/api"
}

output "agent_key_secret_id" {
  description = "AGENT_KEY_SECRET_ID for ReviewBot"
  value       = aws_secretsmanager_secret.agent_api_key.name
}

output "agent_runtime_role_arn" {
  description = "Execution role for the AgentCore runtime (agentcore.json: executionRoleArn)"
  value       = aws_iam_role.agent_runtime.arn
}

output "instance_id" {
  description = "Shell access: aws ssm start-session --target <instance_id>"
  value       = aws_instance.app.id
}
