from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict
from uuid import uuid4


class Source(str, Enum):
    """Source of the raw thought"""
    KEYBOARD = "keyboard"
    MOBILE = "mobile"
    DEVICE = "device"


class IntentType(str, Enum):
    """Type of intent identified in the thought"""
    TASK = "TASK"
    IDEA = "IDEA"
    NOTE = "NOTE"
    QUESTION = "QUESTION"


class ExtractedEntities(BaseModel):
    """
    Entities extracted from a thought using AI.
    Contains people, projects, dates, actions, etc.
    """
    people: List[str] = Field(default_factory=list, description="People mentioned in the thought")
    projects: List[str] = Field(default_factory=list, description="Projects or hashtags mentioned")
    dates: List[str] = Field(default_factory=list, description="Dates mentioned (ISO format)")
    actions: List[str] = Field(default_factory=list, description="Action items extracted")
    urls: List[str] = Field(default_factory=list, description="URLs mentioned")
    keywords: List[str] = Field(default_factory=list, description="Important keywords/topics")
    sentiment: str = Field(default="neutral", description="Overall sentiment (positive/neutral/negative)")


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
    extracted: Optional[ExtractedEntities] = Field(default=None, description="Extracted entities from the thought")


class ThoughtAnalysis(BaseModel):
    """
    Analysis result for a thought.
    Contains extracted intent and structured data.
    """
    model_config = ConfigDict(
        frozen=True,
        json_schema_extra={
            "example": {
                "id": "abc123-456-789",
                "thought_id": "123e4567-e89b-12d3-a456-426614174000",
                "intent_type": "TASK",
                "data": {"title": "Buy groceries", "priority": "medium"},
                "analyzed_at": "2024-01-01T12:00:00",
                "version": 1
            }
        }
    )

    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique analysis identifier")
    thought_id: str = Field(..., description="ID of the thought being analyzed")
    intent_type: IntentType = Field(..., description="Detected intent type")
    data: dict = Field(default_factory=dict, description="Extracted structured data")
    analyzed_at: datetime = Field(default_factory=datetime.utcnow, description="When analysis was performed")
    version: int = Field(default=1, description="Analysis version number")
