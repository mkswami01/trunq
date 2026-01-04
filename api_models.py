from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from uuid import uuid4


class Source(str, Enum):
    """Source of the raw thought"""
    KEYBOARD = "keyboard"
    MOBILE = "mobile"
    DEVICE = "device"


class CaptureRequest(BaseModel):
    """Request model for capturing a new thought"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "content": "Remember to buy groceries",
                "source": "keyboard"
            }
        }
    )

    content: str = Field(..., min_length=1, description="The thought content")
    source: Source = Field(..., description="Source of the thought")


class RawThought(BaseModel):
    """
    Immutable RawThought model representing a captured thought.

    Once created, instances cannot be modified.
    """
    model_config = ConfigDict(
        frozen=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "created_at": "2024-01-01T12:00:00",
                "content": "Remember to buy groceries",
                "source": "keyboard"
            }
        }
    )

    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp of creation")
    content: str = Field(..., min_length=1, description="The thought content")
    source: Source = Field(..., description="Source of the thought")
