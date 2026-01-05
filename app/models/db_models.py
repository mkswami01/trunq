from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, JSON
from datetime import datetime
from app.core.database import Base


class RawThoughtDB(Base):
    """
    Database model for RawThought.
    Represents the storage schema in SQLite.
    """
    __tablename__ = "raw_thoughts"

    id = Column(String, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    content = Column(String, nullable=False)
    source = Column(String, nullable=False)

    def __repr__(self):
        return f"<RawThought(id={self.id}, content={self.content[:20]}...)>"


class ThoughtAnalysisDB(Base):
    """
    Database model for ThoughtAnalysis.
    Stores analysis results for thoughts.
    """
    __tablename__ = "thought_analyses"

    id = Column(String, primary_key=True, index=True)
    thought_id = Column(String, ForeignKey("raw_thoughts.id"), nullable=False, index=True)
    intent_type = Column(String, nullable=False)
    data = Column(JSON, nullable=False, default=dict)
    analyzed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    version = Column(Integer, default=1, nullable=False)

    def __repr__(self):
        return f"<ThoughtAnalysis(id={self.id}, thought_id={self.thought_id}, intent={self.intent_type})>"
