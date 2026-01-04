"""
Simple test to demonstrate RawThought model usage and immutability
"""
from api_models import RawThought, Source


def test_raw_thought_creation():
    """Test creating a RawThought"""
    thought = RawThought(
        content="This is my first thought",
        source=Source.KEYBOARD
    )

    print("✓ RawThought created successfully:")
    print(f"  ID: {thought.id}")
    print(f"  Created at: {thought.created_at}")
    print(f"  Content: {thought.content}")
    print(f"  Source: {thought.source}")
    print()

    return thought


def test_immutability(thought: RawThought):
    """Test that RawThought is immutable"""
    print("Testing immutability...")
    try:
        thought.content = "Try to modify this"
        print("✗ FAILED: RawThought should be immutable!")
    except Exception as e:
        print(f"✓ SUCCESS: RawThought is immutable")
        print(f"  Error: {type(e).__name__}: {e}")
    print()


def test_json_serialization(thought: RawThought):
    """Test JSON serialization"""
    json_data = thought.model_dump()
    print("✓ JSON serialization:")
    print(f"  {json_data}")
    print()

    json_str = thought.model_dump_json()
    print("✓ JSON string:")
    print(f"  {json_str}")
    print()


if __name__ == "__main__":
    print("=" * 50)
    print("RawThought Model Testing")
    print("=" * 50)
    print()

    thought = test_raw_thought_creation()
    test_immutability(thought)
    test_json_serialization(thought)

    print("=" * 50)
    print("All tests completed!")
    print("=" * 50)
