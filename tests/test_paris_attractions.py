
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import search_places

print("\nTesting Paris attraction quality...\n")

try:
    places = search_places("Paris, France", limit=20)

    for index, place in enumerate(places, start=1):
        print(
            f"{index}. {place['name']} "
            f"| {place['category']} "
            f"| Score: {place['quality_score']}"
        )

    print(f"\nTotal qualified attractions: {len(places)}")

except Exception as error:
    print("ERROR:", error)
print("\nCOORDINATE WARNING CHECK")
print("=" * 50)

for place in search_places("Paris, France", limit=20):
    if place.get("coordinate_warning"):
        print(place["name"])
        print(place["coordinate_warning_message"])
        print()
