from enum import StrEnum

from aws_lambda_powertools.shared.dynamodb_deserializer import TypeDeserializer
from pydantic import BaseModel, field_validator


class IntegrationType(StrEnum):
    SPOTIFY = "SPOTIFY"
    TIDAL = "TIDAL"


class Integration(BaseModel):
    id: str
    type: str
    userId: str
    refreshToken: str
    scope: str
    upcomingGigPlaylistId: str

    @classmethod
    @field_validator("id", "type", "userId", "refreshToken", "scope", "upcomingGigPlaylistId")
    def decode(cls, values):
        return TypeDeserializer().deserialize(values)