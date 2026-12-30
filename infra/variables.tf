variable "region" {
  description = "AWS region for everything (Bedrock model and AgentCore must be available here)"
  type        = string
  default     = "eu-central-1"
}

variable "zone" {
  description = "Data centre in the region: a, b or c. Change it if AWS says InsufficientInstanceCapacity"
  type        = string
  default     = "a"
}

variable "app_repo_url" {
  description = "Git URL of the course repo / your fork. Empty = upload the local code instead (see artifacts.tf)"
  type        = string
  default     = ""
}

variable "app_repo_ref" {
  description = "Branch or tag of the app to deploy"
  type        = string
  default     = "main"
}

variable "instance_type" {
  description = "EC2 size. t4g.medium (4 GB) fits MySQL + API + Next.js; t4g.small runs out of memory"
  type        = string
  default     = "t4g.medium"
}

variable "bedrock_model_id" {
  description = "Bedrock inference profile ReviewBot uses"
  type        = string
  default     = "eu.anthropic.claude-haiku-4-5-20251001-v1:0"
}

variable "agent_runtime_name" {
  description = "AgentCore runtime the backend triggers. The CLI names it <project>_<target>_<runtime>"
  type        = string
  default     = "ReviewBot_default_moderator"
}
