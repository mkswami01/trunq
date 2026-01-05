"""
Test script to demonstrate AI-powered thought analysis.
Run this to see how OpenAI analyzes different types of thoughts.
"""

from app.services.analysis_service import AnalysisService

def test_analysis():
    """Test the AI analysis with various thought types"""

    # Initialize the service
    try:
        analyzer = AnalysisService()
    except ValueError as e:
        print(f"Error: {e}")
        print("Make sure OPENAI_API_KEY is set in your .env file")
        return

    # Test cases representing different intent types
    test_thoughts = [
        # TASKS
        "Need to email Sarah about the pricing proposal by Friday",
        "Remind me to call the contractor tomorrow at 2pm",
        "TODO: Fix the authentication bug in production",
        "Should refactor the database queries next week",

        # IDEAS
        "What if we built an AI-powered recipe app from Instagram videos?",
        "Maybe we could add a dark mode feature to the dashboard",
        "Idea: Create a connection graph between related thoughts",

        # QUESTIONS
        "How does background processing work in FastAPI?",
        "What's the best way to handle API rate limiting?",
        "Should we use Celery or APScheduler for background tasks?",

        # NOTES
        "Met with the team today, discussed Q1 roadmap",
        "OpenAI GPT-3.5-turbo costs about $0.002 per thought",
        "Bug in auth.js line 47 - token validation failing"
    ]

    print("=" * 80)
    print("AI-POWERED THOUGHT ANALYSIS TEST")
    print("=" * 80)
    print()

    for i, thought in enumerate(test_thoughts, 1):
        print(f"[{i}] Thought: {thought}")
        print("-" * 80)

        try:
            intent_type, data = analyzer.analyze_intent(thought)

            print(f"Intent: {intent_type.value}")
            print(f"Structured Data:")
            for key, value in data.items():
                print(f"  - {key}: {value}")

        except Exception as e:
            print(f"Error analyzing: {e}")

        print()

    print("=" * 80)
    print("Test complete! Check the results above.")
    print("=" * 80)


if __name__ == "__main__":
    test_analysis()
