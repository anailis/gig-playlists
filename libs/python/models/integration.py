from enum import StrEnum

from pydantic import BaseModel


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