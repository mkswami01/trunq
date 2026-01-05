import os
import json
from typing import Dict, List, Optional
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ExtractionService:
    """
    Service for extracting structured data from thoughts using OpenAI.
    Extracts: people, projects, dates, actions, URLs, etc.
    """

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        self.client = OpenAI(api_key=api_key)

    def extract_entities(self, content: str) -> Dict:
        """
        Extract entities from thought content using GPT-3.5-turbo.

        Returns:
            Dict with extracted entities: people, projects, dates, actions, urls, etc.
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an entity extraction assistant. Extract structured information from user thoughts.
                        Return a JSON object with these fields:
                        - people: List of person names mentioned (e.g., ["Sarah", "John"])
                        - projects: List of project names or hashtags (e.g., ["pricing", "startup"])
                        - dates: List of dates mentioned in ISO format (e.g., ["2025-01-10"])
                        - actions: List of action items extracted (e.g., ["finalize pricing", "talk to Sarah"])
                        - urls: List of URLs mentioned
                        - keywords: List of important keywords/topics
                        - sentiment: Overall sentiment (positive/neutral/negative)

                        If a field has no data, return an empty list or null."""
                    },
                    {
                        "role": "user",
                        "content": f"Extract entities from this thought:\n\n{content}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
                max_tokens=500
            )

            # Parse the JSON response
            extracted = json.loads(response.choices[0].message.content)

            # Ensure all expected fields exist
            return {
                "people": extracted.get("people", []),
                "projects": extracted.get("projects", []),
                "dates": extracted.get("dates", []),
                "actions": extracted.get("actions", []),
                "urls": extracted.get("urls", []),
                "keywords": extracted.get("keywords", []),
                "sentiment": extracted.get("sentiment", "neutral")
            }

        except Exception as e:
            # If extraction fails, return empty structure
            print(f"Extraction error: {e}")
            return {
                "people": [],
                "projects": [],
                "dates": [],
                "actions": [],
                "urls": [],
                "keywords": [],
                "sentiment": "neutral",
                "error": str(e)
            }

    def extract_with_context(self, content: str, previous_thoughts: List[str] = None) -> Dict:
        """
        Extract entities with context from previous thoughts.
        More accurate when you provide related thoughts.

        Args:
            content: The thought to extract from
            previous_thoughts: Optional list of related previous thoughts for context
        """
        # For now, just use basic extraction
        # Later we can enhance this with context
        return self.extract_entities(content)
