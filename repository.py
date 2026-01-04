from sqlalchemy.orm import Session
from typing import List, Optional
from db_models import RawThoughtDB


class RawThoughtRepository:
    """
    Repository layer for RawThought.
    Handles all database operations for raw thoughts.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, id: str, content: str, source: str, created_at) -> RawThoughtDB:
        """Create a new raw thought in the database"""
        db_thought = RawThoughtDB(
            id=id,
            content=content,
            source=source,
            created_at=created_at
        )
        self.db.add(db_thought)
        self.db.commit()
        self.db.refresh(db_thought)
        return db_thought

    def get_by_id(self, thought_id: str) -> Optional[RawThoughtDB]:
        """Get a raw thought by ID"""
        return self.db.query(RawThoughtDB).filter(RawThoughtDB.id == thought_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[RawThoughtDB]:
        """Get all raw thoughts with pagination"""
        return self.db.query(RawThoughtDB).order_by(RawThoughtDB.created_at.desc()).offset(skip).limit(limit).all()

    def get_by_source(self, source: str, skip: int = 0, limit: int = 100) -> List[RawThoughtDB]:
        """Get raw thoughts by source"""
        return self.db.query(RawThoughtDB).filter(
            RawThoughtDB.source == source
        ).order_by(RawThoughtDB.created_at.desc()).offset(skip).limit(limit).all()

    def delete(self, thought_id: str) -> bool:
        """Delete a raw thought by ID"""
        db_thought = self.get_by_id(thought_id)
        if db_thought:
            self.db.delete(db_thought)
            self.db.commit()
            return True
        return False

    def count(self) -> int:
        """Get total count of raw thoughts"""
        return self.db.query(RawThoughtDB).count()
