
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from workflow.graph import tripmate_workflow


result = tripmate_workflow.invoke({
    "origin": "Delhi",
    "destination": "Jaipur",
    "transport_mode": "car",
    "days": 3,
    "travellers": 2,
    "budget": 20000,
    "interests": ["history", "architecture"],
    "warnings": []
})

print("\n========== TRIPMATE AI REPORT ==========")

print("\nTOTAL ATTRACTIONS:", len(result.get("places", [])))

print("\nDAY-WISE AI ITINERARY:")

for day in result.get("itinerary", []):
    print(f"\nDAY {day['day']}")
    print("Summary:", day.get("day_summary", ""))

    for activity in day.get("schedule", []):
        print(
            f"{activity.get('time')} - "
            f"{activity.get('place')}: "
            f"{activity.get('description')}"
        )

    print(
        "Route distance:",
        day.get("total_route_distance_km", 0),
        "km"
    )

print("\nBUDGET BREAKDOWN:")
print(result.get("budget_breakdown"))

print("\nAI BUDGET REVIEW:")
print(result.get("budget_review", "Not available"))

print("\nWARNINGS:")
print(result.get("warnings"))

print("\nFINAL STATUS:")
print(result.get("status"))
