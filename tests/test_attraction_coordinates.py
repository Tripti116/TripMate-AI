
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import photon_search

attractions = [
    "Amber Fort, Jaipur, India",
    "Jaigarh Fort, Jaipur, India"
]

for attraction in attractions:

    print("\n" + "=" * 55)
    print("Searching:", attraction)

    try:
        results = photon_search(attraction, limit=10)

        for result in results:

            properties = result.get("properties", {})
            coordinates = result.get("geometry", {}).get(
                "coordinates", []
            )

            if len(coordinates) < 2:
                continue

            print("\nName:", properties.get("name"))
            print("Type:", properties.get("osm_value"))
            print("City:", properties.get("city"))
            print("State:", properties.get("state"))
            print("Country:", properties.get("country"))
            print("Latitude:", coordinates[1])
            print("Longitude:", coordinates[0])

    except Exception as error:
        print("ERROR:", error)
