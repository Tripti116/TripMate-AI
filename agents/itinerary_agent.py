
import json

from tools.routing_tool import calculate_route
from agents.llm_client import generate_response


def calculate_distance(place1, place2):
    result = calculate_route(
        place1["latitude"],
        place1["longitude"],
        place2["latitude"],
        place2["longitude"]
    )

    if "error" in result:
        return float("inf")

    return result["distance_km"]


def group_nearby_places(places, days):
    """Distribute attractions into balanced geographical groups."""

    if not places:
        return [[] for _ in range(days)]

    sorted_places = sorted(
        places,
        key=lambda p: (
            round(p["longitude"], 2),
            round(p["latitude"], 2)
        )
    )

    groups = [[] for _ in range(days)]

    for index, place in enumerate(sorted_places):
        groups[index % days].append(place)

    for group in groups:
        if len(group) <= 1:
            continue

        ordered = [group.pop(0)]

        while group:
            current = ordered[-1]

            nearest = min(
                group,
                key=lambda place: calculate_distance(current, place)
            )

            ordered.append(nearest)
            group.remove(nearest)

        group.extend(ordered)

    return groups


def generate_day_description(day, activities, destination, interests):
    """Use Gemini to generate a readable daily travel plan."""

    prompt = f"""
You are TripMate, an expert travel itinerary planner.

Destination: {destination}
Day: {day}
User interests: {interests}

These are the actual attractions selected for this day:
{json.dumps(activities, ensure_ascii=False)}

Create a practical travel schedule.

Requirements:
1. Use only the supplied attractions.
2. Keep the same attraction order.
3. Suggest a reasonable morning, afternoon and evening schedule.
4. Give a short explanation for each visit.
5. Do not invent opening hours or ticket prices.
6. Avoid claiming that travel times are verified unless supplied.

Return ONLY valid JSON:

{{
  "day_summary": "Short summary",
  "schedule": [
    {{
      "time": "Morning",
      "place": "Attraction name",
      "description": "What to explore"
    }}
  ]
}}
"""

    try:
        response = generate_response(prompt)

        cleaned = (
            response.strip()
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        return json.loads(cleaned)

    except Exception as error:
        print(f"[Itinerary Agent] Gemini error: {error}")

        return {
            "day_summary": f"Explore {destination} on day {day}.",
            "schedule": [
                {
                    "time": "Flexible",
                    "place": item["place"],
                    "description": "Explore this attraction."
                }
                for item in activities
            ]
        }


def itinerary_agent(state):
    """Generate a geographically organised AI travel itinerary."""

    print("\n[Itinerary Agent] Planning AI-powered itinerary...")

    places = state.get("places", [])
    days = state.get("days", 1)
    destination = state.get("destination", "")
    interests = state.get("interests", [])

    if days < 1:
        return {
            "itinerary": [],
            "warnings": ["Trip duration must be at least one day."]
        }

    if not places:
        return {
            "itinerary": [],
            "warnings": ["No attractions available."]
        }

    groups = group_nearby_places(places, days)

    itinerary = []

    for day_number, group in enumerate(groups, start=1):

        activities = []
        total_distance = 0

        for index, place in enumerate(group):

            route_info = None

            if index > 0:
                previous = group[index - 1]

                route_info = calculate_route(
                    previous["latitude"],
                    previous["longitude"],
                    place["latitude"],
                    place["longitude"]
                )

                if "error" not in route_info:
                    total_distance += route_info["distance_km"]

            activities.append({
                "place": place["name"],
                "category": place["category"],
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "ai_reason": place.get("ai_reason", ""),
                "route_from_previous": route_info
            })

        ai_plan = generate_day_description(
            day_number,
            activities,
            destination,
            interests
        )

        itinerary.append({
            "day": day_number,
            "activities": activities,
            "day_summary": ai_plan.get("day_summary", ""),
            "schedule": ai_plan.get("schedule", []),
            "total_route_distance_km": round(total_distance, 2)
        })

    print(
        f"[Itinerary Agent] Generated {len(itinerary)} AI day plans."
    )

    return {
        "itinerary": itinerary,
        "warnings": []
    }
