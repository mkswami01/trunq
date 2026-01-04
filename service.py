from sqlalchemy.orm import Session
from typing import List, Optional
from api_models import RawThought, CaptureRequest
from repository import RawThoughtRepository
from db_models import RawThoughtDB


class RawThoughtService:
    """
    Service layer for RawThought.
    Contains business logic and coordinates between API and repository layers.
    """

    def __init__(self, db: Session):
        self.repository = RawThoughtRepository(db)

    def capture_thought(self, request: CaptureRequest) -> RawThought:
        """
        Capture a new thought.
        Creates an immutable RawThought and persists it to the database.
        """
        # Create immutable RawThought (this generates ID and timestamp)
        thought = RawThought(content=request.content, source=request.source)

        # Persist to database
        self.repository.create(
            id=thought.id,
            content=thought.content,
            source=thought.source.value,
            created_at=thought.created_at
        )

        return thought

    def get_thought(self, thought_id: str) -> Optional[RawThought]:
        """Get a specific thought by ID"""
        db_thought = self.repository.get_by_id(thought_id)
        if db_thought:
            return self._to_domain_model(db_thought)
        return None

    def list_thoughts(self, skip: int = 0, limit: int = 100) -> List[RawThought]:
        """List all thoughts with pagination"""
        db_thoughts = self.repository.get_all(skip=skip, limit=limit)
        return [self._to_domain_model(db_thought) for db_thought in db_thoughts]

    def list_thoughts_by_source(self, source: str, skip: int = 0, limit: int = 100) -> List[RawThought]:
        """List thoughts by source with pagination"""
        db_thoughts = self.repository.get_by_source(source=source, skip=skip, limit=limit)
        return [self._to_domain_model(db_thought) for db_thought in db_thoughts]

    def delete_thought(self, thought_id: str) -> bool:
        """Delete a thought by ID"""
        return self.repository.delete(thought_id)

    def get_stats(self) -> dict:
        """Get statistics about thoughts"""
        return {
            "total_thoughts": self.repository.count()
        }

    @staticmethod
    def _to_domain_model(db_thought: RawThoughtDB) -> RawThought:
        """Convert database model to domain model"""
        return RawThought(
            id=db_thought.id,
            content=db_thought.content,
            source=db_thought.source,
            created_at=db_thought.created_at
        )
