import sys
from pathlib import Path

# Add the project root to Python's import path
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import search_cities

print("Testing Switzerland independently...\n")

try:
    cities = search_cities("Switzerland", limit=15)

    for index, city in enumerate(cities, start=1):
        print(
            f"{index}. {city['name']} "
            f"| Population: {city['population']:,} "
            f"| Type: {city['place_type']}"
        )

except Exception as error:
    print("ERROR:", error)