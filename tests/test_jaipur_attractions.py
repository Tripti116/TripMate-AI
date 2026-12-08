import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import search_places

places = search_places("Jaipur, India", limit=20)

print("\nJAIPUR ATTRACTION COORDINATES")
print("=" * 60)

for place in places:
    if "Amber Fort" in place["name"] or "Jaigarh Fort" in place["name"]:
        print(f"\nName: {place['name']}")
        print(f"Latitude: {place['latitude']}")
        print(f"Longitude: {place['longitude']}")
        print(f"Distance: {place['distance_meters']} metres")
        