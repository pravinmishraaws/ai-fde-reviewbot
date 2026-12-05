from strands.models import BedrockModel

from . import config


def bedrock_model() -> BedrockModel:
    # No temperature: newer Claude models reject it, and consistency comes from evals, not sampling settings.
    return BedrockModel(model_id=config.BEDROCK_MODEL_ID, region_name=config.AWS_REGION)
