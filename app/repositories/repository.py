from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.db_models import RawThoughtDB, ThoughtAnalysisDB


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


class ThoughtAnalysisRepository:
    """
    Repository layer for ThoughtAnalysis.
    Handles all database operations for thought analyses.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        id: str,
        thought_id: str,
        intent_type: str,
        data: dict,
        analyzed_at,
        version: int
    ) -> ThoughtAnalysisDB:
        """Create a new thought analysis in the database"""
        db_analysis = ThoughtAnalysisDB(
            id=id,
            thought_id=thought_id,
            intent_type=intent_type,
            data=data,
            analyzed_at=analyzed_at,
            version=version
        )
        self.db.add(db_analysis)
        self.db.commit()
        self.db.refresh(db_analysis)
        return db_analysis

    def get_by_id(self, analysis_id: str) -> Optional[ThoughtAnalysisDB]:
        """Get an analysis by ID"""
        return self.db.query(ThoughtAnalysisDB).filter(ThoughtAnalysisDB.id == analysis_id).first()

    def get_by_thought_id(self, thought_id: str) -> Optional[ThoughtAnalysisDB]:
        """Get the latest analysis for a thought"""
        return self.db.query(ThoughtAnalysisDB).filter(
            ThoughtAnalysisDB.thought_id == thought_id
        ).order_by(ThoughtAnalysisDB.version.desc()).first()

    def get_all_by_thought_id(self, thought_id: str) -> List[ThoughtAnalysisDB]:
        """Get all analyses for a thought (all versions)"""
        return self.db.query(ThoughtAnalysisDB).filter(
            ThoughtAnalysisDB.thought_id == thought_id
        ).order_by(ThoughtAnalysisDB.version.desc()).all()

    def get_by_intent_type(
        self,
        intent_type: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ThoughtAnalysisDB]:
        """Get analyses by intent type"""
        return self.db.query(ThoughtAnalysisDB).filter(
            ThoughtAnalysisDB.intent_type == intent_type
        ).order_by(ThoughtAnalysisDB.analyzed_at.desc()).offset(skip).limit(limit).all()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[ThoughtAnalysisDB]:
        """Get all analyses with pagination"""
        return self.db.query(ThoughtAnalysisDB).order_by(
            ThoughtAnalysisDB.analyzed_at.desc()
        ).offset(skip).limit(limit).all()

    def delete(self, analysis_id: str) -> bool:
        """Delete an analysis by ID"""
        db_analysis = self.get_by_id(analysis_id)
        if db_analysis:
            self.db.delete(db_analysis)
            self.db.commit()
            return True
        return False

    def count(self) -> int:
        """Get total count of analyses"""
        return self.db.query(ThoughtAnalysisDB).count()

    def count_by_intent_type(self, intent_type: str) -> int:
        """Get count of analyses by intent type"""
        return self.db.query(ThoughtAnalysisDB).filter(
            ThoughtAnalysisDB.intent_type == intent_type
        ).count()
