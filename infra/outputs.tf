output "site_url" {
  description = "The Book Review App (moderator login: mod@example.com, password from moderator_password_command)"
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

output "moderator_password_command" {
  description = "Shows the moderator password of the live site (it is not the demo password)"
  value       = "aws secretsmanager get-secret-value --region ${var.region} --secret-id ${aws_secretsmanager_secret.app.name} --query SecretString --output text | python3 -c 'import json,sys; print(json.load(sys.stdin)[\"moderator_password\"])'"
}

output "update_command" {
  description = "Brings new app code or a new agent key to the running server. The database stays. Prints an id: check the result as shown in infra/README.md"
  value       = "aws ssm send-command --region ${var.region} --instance-ids ${aws_instance.app.id} --document-name AWS-RunShellScript --parameters commands=/opt/reviewbot/update.sh --query Command.CommandId --output text"
}
