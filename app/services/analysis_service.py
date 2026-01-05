"""
OpenAI-powered analysis service for thought intent detection.
Analyzes thoughts to determine intent and extract structured data.
"""

import os
import json
from typing import Dict, Tuple
from openai import OpenAI
from dotenv import load_dotenv

from app.models.api_models import IntentType

load_dotenv()


class AnalysisService:
    """
    Service for analyzing thoughts using OpenAI.
    Detects intent type (TASK, IDEA, NOTE, QUESTION) and extracts structured data.
    """

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        self.client = OpenAI(api_key=api_key)

    def analyze_intent(self, content: str) -> Tuple[IntentType, Dict]:
        """
        Analyze a thought to determine its intent and extract structured data.

        Args:
            content: The thought content to analyze

        Returns:
            Tuple of (IntentType, structured_data_dict)

        Cost: ~$0.002 per thought (GPT-3.5-turbo)
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an intent classifier for a thought capture system.

Analyze the thought and classify it into one of these categories:
- TASK: Action items, todos, things to do, reminders, meetings
- IDEA: Creative ideas, suggestions, "what if" thoughts, potential projects
- NOTE: Information to remember, observations, facts, references
- QUESTION: Questions, things to research, uncertainties

Return JSON with:
{
  "intent": "TASK" | "IDEA" | "NOTE" | "QUESTION",
  "data": {
    // For TASK:
    "title": "short task description",
    "priority": "high" | "medium" | "low",
    "due_date": "YYYY-MM-DD or null",

    // For IDEA:
    "title": "idea title",
    "category": "product" | "technical" | "business" | "creative",

    // For NOTE:
    "title": "note summary",
    "category": "information" | "reference" | "observation",

    // For QUESTION:
    "question": "the question",
    "category": "research" | "decision" | "clarification"
  },
  "confidence": 0.0-1.0
}

Be smart about context. "Maybe we should..." is likely a TASK or IDEA. "I wonder..." is a QUESTION.
Extract due dates from natural language ("tomorrow", "next week", "Friday")."""
                    },
                    {
                        "role": "user",
                        "content": f"Classify this thought: {content}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=300
            )

            # Parse response
            result = json.loads(response.choices[0].message.content)

            # Validate and extract intent
            intent_str = result.get("intent", "NOTE").upper()
            try:
                intent_type = IntentType[intent_str]
            except KeyError:
                intent_type = IntentType.NOTE  # Default fallback

            # Get structured data
            data = result.get("data", {})
            data["confidence"] = result.get("confidence", 0.8)

            return intent_type, data

        except Exception as e:
            print(f"OpenAI analysis failed: {e}")
            # Fallback to simple keyword detection
            return self._fallback_analysis(content)

    def _fallback_analysis(self, content: str) -> Tuple[IntentType, Dict]:
        """
        Fallback analysis when OpenAI fails.
        Uses simple keyword matching.
        """
        content_lower = content.lower()

        if any(word in content_lower for word in ["todo", "task", "need to", "must", "should", "remind"]):
            return IntentType.TASK, {
                "title": content[:50],
                "priority": "medium",
                "confidence": 0.5
            }
        elif any(word in content_lower for word in ["idea", "what if", "maybe", "could", "build", "create"]):
            return IntentType.IDEA, {
                "title": content[:50],
                "category": "general",
                "confidence": 0.5
            }
        elif "?" in content:
            return IntentType.QUESTION, {
                "question": content,
                "category": "general",
                "confidence": 0.6
            }
        else:
            return IntentType.NOTE, {
                "title": content[:50],
                "category": "information",
                "confidence": 0.5
            }
