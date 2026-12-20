from datetime import date

from aws_lambda_powertools.utilities.parser import BaseModel


class Gig(BaseModel):
    id: str
    artist: str
    userId: str
    date: date
    spotifyArtistId: str
