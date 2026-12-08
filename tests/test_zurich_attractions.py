
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import search_places

print("\n" + "=" * 60)
print("TRIPMATE - ZURICH CATEGORY ACCURACY ANALYSIS")
print("=" * 60)

try:
    places = search_places("Zurich, Switzerland", limit=20)

    for index, place in enumerate(places, start=1):

        print("\n" + "-" * 60)
        print(f"{index}. {place['name']}")
        print(f"Current Category: {place['category']}")
        print(f"Quality Score: {place['quality_score']}/15")

        print("Wikipedia Evidence:")

        for category in place.get("wikipedia_categories", []):
            print(f"  - {category}")

    print("\n" + "=" * 60)
    print(f"TOTAL ATTRACTIONS: {len(places)}")
    print("=" * 60)

except Exception as error:
    print("\nERROR:", error)
