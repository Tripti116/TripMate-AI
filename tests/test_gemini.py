
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agents.llm_client import generate_response


try:
    print("Connecting to Gemini...")

    response = generate_response(
        "You are TripMate, an AI travel assistant. "
        "Introduce yourself in two short sentences."
    )

    print("\nGemini Response:")
    print(response)

    print("\nGemini connection successful!")

except Exception as error:
    print("\nGemini connection failed.")
    print("Error:", error)
