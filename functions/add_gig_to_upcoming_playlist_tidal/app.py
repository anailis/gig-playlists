import logging

from aws_lambda_powertools.utilities.typing import LambdaContext


logger = logging.getLogger()


def lambda_handler(event: dict[str, str], context: LambdaContext) -> dict:
    logger.warning("Stub! Not implemented!")
    return {}
