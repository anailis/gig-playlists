import base64
import logging
import os

import boto3
from aws_lambda_powertools.utilities.typing import LambdaContext

from models.gig import Gig
from models.integration import Integration
from oauth import exchange_refresh_token

logger = logging.getLogger()
kms_client = boto3.client("kms")

TIDAL_REFRESH_TOKEN_URL = "https://auth.tidal.com/v1/oauth2/token"


def lambda_handler(event, context: LambdaContext) -> dict:
    """
    Receives an event from an EventBridge bus
    detail.detail contains a gig and an integration
    """
    nested_event = event["detail"]["detail"]
    gig = Gig(**nested_event["gig"])
    integration = Integration(**nested_event["integration"])

    refresh_token = kms_client.decrypt(
        KeyId=os.environ["KEY_ID"],
        CiphertextBlob=base64.b64decode(integration.refreshToken),
    )["Plaintext"].decode("utf-8")

    access_token = exchange_refresh_token(
        refresh_token=refresh_token,
        refresh_token_uri=TIDAL_REFRESH_TOKEN_URL,
        client_id=os.environ["TIDAL_CLIENT_ID"],
    )

    # TODO: search for artist ID based on name

    logger.warning("Stub! Not implemented!")
    return {}
