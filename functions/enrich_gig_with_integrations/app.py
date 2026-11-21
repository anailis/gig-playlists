import os

import boto3
from boto3.dynamodb.types import TypeDeserializer
from aws_lambda_powertools.utilities.typing import LambdaContext

from gigs_db.gigs_db_service import GigsDbService
from models.gig import Gig


dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])
gigs_db_service = GigsDbService(table)


def lambda_handler(events, context: LambdaContext):
    """
    Enriches a batch of gigs with details of the integrations available for a user
    Used to trigger downstream integration specific Lambdas
    """
    bus_events = []
    user_details = {}
    deserializer = TypeDeserializer()

    for event in events:
        # FIXME: why isn't this handled by the model's decode method?
        new_image = {
            key: deserializer.deserialize(value)
            for key, value in event["dynamodb"]["NewImage"].items()
        }
        gig = Gig(**new_image)
        if gig.userId not in user_details:
            user_details[gig.userId] = gigs_db_service.get_integrations_for_user(gig.userId)

        for integration in user_details[gig.userId]:
            bus_event = {
                "source": "gigs",
                "target_integration": integration["type"],
                "detail": {
                    "gig": gig.model_dump(mode="json"),
                    "integration": integration,
                },
            }
            bus_events.append(bus_event)

    return bus_events