
import sys
from pathlib import Path

# Add project root to Python path
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import search_places


def test_attractions():

    print("\n" + "=" * 60)
    print("       TRIPMATE - ATTRACTION QUALITY ANALYSIS")
    print("=" * 60)

    destination = "Tokyo"

    try:
        places = search_places(destination, limit=20)

        if not places:
            print("\nNo qualified attractions found.")
            return

        print(f"\nDestination: {destination}")
        print(f"Total qualified attractions: {len(places)}")

        for index, place in enumerate(places, start=1):

            print("\n" + "-" * 60)
            print(f"{index}. {place['name']}")

            print(f"Category: {place['category']}")
            print(f"Quality Score: {place['quality_score']}/15")

            print(
                f"Distance: {place['distance_meters']} metres"
            )

            print("Wikipedia Evidence:")

            categories = place.get(
                "wikipedia_categories", []
            )

            if categories:
                for category in categories:
                    print(f"  - {category}")
            else:
                print("  No Wikipedia categories available.")

        print("\n" + "=" * 60)
        print("ATTRACTION ANALYSIS COMPLETED")
        print("=" * 60)

    except Exception as error:
        print("\nERROR:", error)


if __name__ == "__main__":
    test_attractions()
