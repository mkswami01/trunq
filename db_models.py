from sqlalchemy import Column, String, DateTime
from datetime import datetime
from database import Base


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
