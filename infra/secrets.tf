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

# The app's own secrets on AWS. The values in docker-compose.yml are public demo values, for your laptop only.
resource "random_password" "app" {
  for_each = toset(["jwt_secret", "db_password", "db_root_password", "moderator_password"])
  length   = 32
  special  = false
}

resource "aws_secretsmanager_secret" "app" {
  name                    = "${local.name}/app"
  description             = "Book Review App: login signing key, database passwords, moderator password"
  recovery_window_in_days = 0
}

resource "aws_secretsmanager_secret_version" "app" {
  secret_id     = aws_secretsmanager_secret.app.id
  secret_string = jsonencode({ for name, password in random_password.app : name => password.result })
}
