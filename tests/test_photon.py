
import requests
import json

url = "https://photon.komoot.io/api/"

params = {
    "q": "Tokyo, Japan",
    "limit": 10,
    "lang": "en"
}

response = requests.get(
    url,
    params=params,
    headers={"User-Agent": "TripMateAI/1.0"},
    timeout=30
)

print("Status:", response.status_code)

for feature in response.json().get("features", []):
    properties = feature.get("properties", {})

    print("\n-------------------------")
    print("Name:", properties.get("name"))
    print("OSM type:", properties.get("osm_type"))
    print("OSM value:", properties.get("osm_value"))
    print("Country:", properties.get("country"))
    print("State:", properties.get("state"))
    print("Coordinates:", feature.get("geometry", {}).get("coordinates"))
