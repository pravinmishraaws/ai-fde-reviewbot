terraform {
  required_version = ">= 1.10"

  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 6.0" }
    random  = { source = "hashicorp/random", version = "~> 3.6" }
    archive = { source = "hashicorp/archive", version = "~> 2.7" }
  }

  # Local state keeps the crash course simple: one person, one demo, destroyed the same day.
  # For a real client, use an S3 backend with `use_lockfile = true`.
}

provider "aws" {
  region      = var.region
  max_retries = 10 # show an AWS error after a few minutes, not after half an hour

  default_tags {
    tags = {
      Project   = "reviewbot"
      ManagedBy = "terraform"
      Course    = "ai-fde"
    }
  }
}

data "aws_caller_identity" "current" {}

locals {
  name       = "reviewbot"
  account_id = data.aws_caller_identity.current.account_id
}
