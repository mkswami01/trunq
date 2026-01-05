from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.api_models import RawThought, CaptureRequest, ThoughtAnalysis, IntentType, ExtractedEntities
from app.repositories.repository import RawThoughtRepository, ThoughtAnalysisRepository
from app.models.db_models import RawThoughtDB, ThoughtAnalysisDB
from app.services.extraction_service import ExtractionService
from app.services.analysis_service import AnalysisService


class RawThoughtService:
    """
    Service layer for RawThought.
    Contains business logic and coordinates between API and repository layers.
    """

    def __init__(self, db: Session):
        self.repository = RawThoughtRepository(db)
        try:
            self.extractor = ExtractionService()
        except ValueError:
            # If OpenAI API key is not set, disable extraction
            self.extractor = None

    def capture_thought(self, request: CaptureRequest) -> RawThought:
        """
        Capture a new thought.
        Creates an immutable RawThought and persists it to the database.
        Extracts entities using OpenAI if available.
        """
        # Extract entities if extractor is available
        extracted_data = None
        if self.extractor:
            try:
                entities_dict = self.extractor.extract_entities(request.content)
                extracted_data = ExtractedEntities(**entities_dict)
            except Exception as e:
                print(f"Extraction failed: {e}")
                # Continue without extraction

        # Create immutable RawThought (this generates ID and timestamp)
        thought = RawThought(
            content=request.content,
            source=request.source,
            extracted=extracted_data
        )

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


class ThoughtAnalysisService:
    """
    Service layer for ThoughtAnalysis.
    Contains business logic for analyzing thoughts and managing analysis results.
    """

    def __init__(self, db: Session):
        self.repository = ThoughtAnalysisRepository(db)
        self.thought_repository = RawThoughtRepository(db)
        try:
            self.analyzer = AnalysisService()
        except ValueError:
            # If OpenAI API key is not set, use fallback
            self.analyzer = None

    def analyze_thought(self, thought_id: str) -> Optional[ThoughtAnalysis]:
        """
        Analyze a thought using OpenAI to detect intent and extract structured data.
        Falls back to keyword matching if OpenAI is unavailable.
        """
        # Check if thought exists
        db_thought = self.thought_repository.get_by_id(thought_id)
        if not db_thought:
            return None

        # Get the latest version number for this thought
        existing_analysis = self.repository.get_by_thought_id(thought_id)
        version = (existing_analysis.version + 1) if existing_analysis else 1

        # Perform AI-powered analysis
        if self.analyzer:
            intent_type, extracted_data = self.analyzer.analyze_intent(db_thought.content)
        else:
            # Fallback if OpenAI is not available
            intent_type, extracted_data = self._perform_analysis(db_thought.content)

        # Create analysis object
        analysis = ThoughtAnalysis(
            thought_id=thought_id,
            intent_type=intent_type,
            data=extracted_data,
            version=version
        )

        # Persist to database
        self.repository.create(
            id=analysis.id,
            thought_id=analysis.thought_id,
            intent_type=analysis.intent_type.value,
            data=analysis.data,
            analyzed_at=analysis.analyzed_at,
            version=analysis.version
        )

        return analysis

    def get_analysis(self, analysis_id: str) -> Optional[ThoughtAnalysis]:
        """Get a specific analysis by ID"""
        db_analysis = self.repository.get_by_id(analysis_id)
        if db_analysis:
            return self._to_domain_model(db_analysis)
        return None

    def get_analysis_for_thought(self, thought_id: str) -> Optional[ThoughtAnalysis]:
        """Get the latest analysis for a specific thought"""
        db_analysis = self.repository.get_by_thought_id(thought_id)
        if db_analysis:
            return self._to_domain_model(db_analysis)
        return None

    def get_all_analyses_for_thought(self, thought_id: str) -> List[ThoughtAnalysis]:
        """Get all analysis versions for a specific thought"""
        db_analyses = self.repository.get_all_by_thought_id(thought_id)
        return [self._to_domain_model(db_analysis) for db_analysis in db_analyses]

    def list_analyses(self, skip: int = 0, limit: int = 100) -> List[ThoughtAnalysis]:
        """List all analyses with pagination"""
        db_analyses = self.repository.get_all(skip=skip, limit=limit)
        return [self._to_domain_model(db_analysis) for db_analysis in db_analyses]

    def list_analyses_by_intent(
        self,
        intent_type: IntentType,
        skip: int = 0,
        limit: int = 100
    ) -> List[ThoughtAnalysis]:
        """List analyses by intent type with pagination"""
        db_analyses = self.repository.get_by_intent_type(
            intent_type=intent_type.value,
            skip=skip,
            limit=limit
        )
        return [self._to_domain_model(db_analysis) for db_analysis in db_analyses]

    def delete_analysis(self, analysis_id: str) -> bool:
        """Delete an analysis by ID"""
        return self.repository.delete(analysis_id)

    def get_stats(self) -> dict:
        """Get statistics about analyses"""
        return {
            "total_analyses": self.repository.count(),
            "by_intent": {
                "tasks": self.repository.count_by_intent_type(IntentType.TASK.value),
                "ideas": self.repository.count_by_intent_type(IntentType.IDEA.value),
                "notes": self.repository.count_by_intent_type(IntentType.NOTE.value),
                "questions": self.repository.count_by_intent_type(IntentType.QUESTION.value),
            }
        }

    @staticmethod
    def _perform_analysis(content: str) -> tuple[IntentType, dict]:
        """
        Fallback analysis using simple keyword matching.
        Used only when OpenAI is unavailable.
        """
        content_lower = content.lower()

        # Simple keyword-based detection (placeholder)
        if any(word in content_lower for word in ["todo", "task", "do ", "need to", "must", "should"]):
            return IntentType.TASK, {"title": content[:50], "priority": "medium"}
        elif any(word in content_lower for word in ["idea", "what if", "maybe", "could", "build", "create", "idea"]):
            return IntentType.IDEA, {"title": content[:50], "category": "general"}
        elif "?" in content:
            return IntentType.QUESTION, {"question": content}
        else:
            return IntentType.NOTE, {"note": content}

    @staticmethod
    def _to_domain_model(db_analysis: ThoughtAnalysisDB) -> ThoughtAnalysis:
        """Convert database model to domain model"""
        return ThoughtAnalysis(
            id=db_analysis.id,
            thought_id=db_analysis.thought_id,
            intent_type=db_analysis.intent_type,
            data=db_analysis.data,
            analyzed_at=db_analysis.analyzed_at,
            version=db_analysis.version
        )
