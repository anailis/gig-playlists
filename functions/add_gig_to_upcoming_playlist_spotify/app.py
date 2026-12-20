import base64
import os

import boto3
import spotipy
from aws_lambda_powertools.logging import Logger
from spotipy import SpotifyOAuth

from aws_lambda_powertools.utilities.typing import LambdaContext

from models.integration import Integration
from spotify.spotify_playlist_client import SpotifyPlaylistClient
from upcoming_playlist.upcoming_playlist_client import UpcomingPlaylistClient
from models.gig import Gig


ssm_client = boto3.client("ssm")
scheduler_client = boto3.client("scheduler")
kms_client = boto3.client("kms")
logger = Logger()

auth = SpotifyOAuth(
    client_id=ssm_client.get_parameter(Name="/spotify/client_id")["Parameter"]["Value"],
    client_secret=ssm_client.get_parameter(
        Name="/spotify/client_secret", WithDecryption=True
    )["Parameter"]["Value"],
    redirect_uri=os.environ["SPOTIFY_REDIRECT_URI"],
    scope=[
        "playlist-modify-public",
        "playlist-modify-private",
        "playlist-read-private",
        "playlist-read-collaborative",
    ],
)


@logger.inject_lambda_context(log_event=True)
def lambda_handler(event, context: LambdaContext) -> str:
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
    response = auth.refresh_access_token(refresh_token)

    spotify = spotipy.Spotify(auth=response["access_token"])
    client = UpcomingPlaylistClient(
        playlist_id=integration.upcomingGigPlaylistId,
        scheduler=scheduler_client,
        spotify_client=SpotifyPlaylistClient(spotify),
        target_arn=os.environ["REMOVE_LAMBDA_ARN"],
        role_arn=os.environ["SCHEDULER_ROLE_ARN"],
    )

    return client.process_gigs([gig])
