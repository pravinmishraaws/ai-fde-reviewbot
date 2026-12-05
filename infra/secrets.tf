# The shared key the agent sends as `x-agent-key`. Generated here, never typed or committed.

resource "random_password" "agent_api_key" {
  length  = 40
  special = false
}

resource "aws_secretsmanager_secret" "agent_api_key" {
  name                    = "${local.name}/agent-api-key"
  description             = "ReviewBot -> Book Review API key (x-agent-key header)"
  recovery_window_in_days = 0 # delete immediately on destroy, so the demo can be re-created
}

resource "aws_secretsmanager_secret_version" "agent_api_key" {
  secret_id     = aws_secretsmanager_secret.agent_api_key.id
  secret_string = random_password.agent_api_key.result
}
