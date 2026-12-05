import os
from pathlib import Path

from dotenv import load_dotenv

# Finds .env in the project root.
load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "eu-central-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "eu.anthropic.claude-haiku-4-5-20251001-v1:0")

BOOKREVIEW_API_URL = os.getenv("BOOKREVIEW_API_URL", "http://localhost:3001/api")
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "")

GUIDELINES_PATH = Path(os.getenv("GUIDELINES_PATH", Path(__file__).parent.parent / "guidelines.md"))
