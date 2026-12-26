from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CreateSecretRequest(BaseModel):
    secret: str = Field(min_length=1, max_length=10_000)
    expires_in: Literal["1h", "1d", "7d"] = "1d"


class CreateSecretResponse(BaseModel):
    token: str
    expires_at: datetime


class RevealSecretRequest(BaseModel):
    token: str = Field(min_length=1, max_length=100)


class RevealSecretResponse(BaseModel):
    secret: str = Field(min_length=1, max_length=10_000)
