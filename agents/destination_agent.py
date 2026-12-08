
import json

from tools.location_tool import search_places
from agents.llm_client import generate_response


def destination_agent(state):
    """
    Research real attractions and use Gemini to filter and rank
    them according to the user's travel interests.
    """

    print("\n[Destination Agent] Starting AI destination research...")

    destination = state.get("destination", "").strip()
    interests = state.get("interests", [])

    if not destination:
        return {
            "places": [],
            "warnings": ["Destination was not provided."],
            "status": "failed"
        }

    try:
        # STEP 1: Discover real attractions
        places = search_places(destination, limit=30)

        if not places:
            return {
                "places": [],
                "warnings": [f"No attractions found for {destination}."],
                "status": "failed"
            }

        # STEP 2: Prepare attraction information for Gemini
        attraction_data = [
            {
                "name": place["name"],
                "category": place.get("category", "unknown")
            }
            for place in places
        ]

        prompt = f"""
You are TripMate's expert destination research agent.

Destination: {destination}
User interests: {interests}

Here are the real places discovered by our location tool:

{json.dumps(attraction_data, ensure_ascii=False)}

YOUR TASK:

1. Select attractions genuinely suitable for the user's interests.
2. Rank the selected attractions from most relevant to least relevant.
3. Prefer genuine tourist attractions, historical monuments,
   museums, forts, palaces, gardens and heritage sites.
4. Exclude hotels, accommodation businesses, cinemas,
   offices and unrelated institutions.
5. Do not recommend places that are clearly irrelevant
   to the user's interests.
6. Only select names from the supplied list.
7. Never invent attractions.
8. Give a short, factual reason for each recommendation.
9. Return a maximum of 15 recommendations.
10. If the interests are broad, select the most notable
    tourist attractions in the destination.

Return ONLY valid JSON in this exact format:

{{
    "recommendations": [
        {{
            "name": "Exact attraction name from the list",
            "reason": "Short reason for recommending it"
        }}
    ]
}}
"""

        # STEP 3: Generate AI recommendations
        ai_response = generate_response(prompt)

        cleaned_response = (
            ai_response.strip()
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        recommendations = json.loads(cleaned_response)

        if not isinstance(recommendations.get("recommendations"), list):
            raise ValueError("Invalid recommendation format from Gemini.")

        # STEP 4: Match Gemini recommendations with real places
        place_map = {
            place["name"].strip().lower(): place
            for place in places
        }

        selected_places = []
        seen_names = set()

        for item in recommendations["recommendations"]:

            name = item.get("name", "").strip()
            reason = item.get("reason", "").strip()

            key = name.lower()

            # Reject invented or duplicate attraction names
            if key not in place_map or key in seen_names:
                continue

            place = place_map[key].copy()

            place["ai_reason"] = (
                reason or "Recommended as a tourist attraction."
            )

            selected_places.append(place)
            seen_names.add(key)

        if not selected_places:
            raise ValueError(
                "Gemini did not return any valid attractions."
            )

        # STEP 5: Return attractions in Gemini's ranking order
        print(
            f"[Destination Agent] Selected "
            f"{len(selected_places)} relevant attractions."
        )

        return {
            "places": selected_places,
            "warnings": [],
            "status": "research_completed"
        }

    except Exception as error:
        print(f"[Destination Agent] Error: {error}")

        return {
            "places": [],
            "warnings": [
                f"Destination research failed: {str(error)}"
            ],
            "status": "failed"
        }
