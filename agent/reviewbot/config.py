import os
from pathlib import Path

from dotenv import load_dotenv

# Finds .env in the project root (outside agent/, which is zipped and uploaded on deploy).
load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "eu-central-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "eu.anthropic.claude-haiku-4-5-20251001-v1:0")

BOOKREVIEW_API_URL = os.getenv("BOOKREVIEW_API_URL", "http://localhost:3001/api")
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "")
# In AWS the key lives in Secrets Manager. Locally it comes from .env.
AGENT_KEY_SECRET_ID = os.getenv("AGENT_KEY_SECRET_ID", "")


def agent_api_key() -> str:
    if AGENT_KEY_SECRET_ID:
        import boto3

        return boto3.client("secretsmanager", region_name=AWS_REGION).get_secret_value(SecretId=AGENT_KEY_SECRET_ID)[
            "SecretString"
        ]
    return AGENT_API_KEY

GUIDELINES_PATH = Path(os.getenv("GUIDELINES_PATH", Path(__file__).parent.parent / "guidelines.md"))
