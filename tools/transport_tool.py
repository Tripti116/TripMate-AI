
import requests


OSRM_URL = "https://router.project-osrm.org/route/v1/driving"

# Illustrative cost assumptions, not live market fares.
COST_PER_KM = {
    "car": 12,
    "cab": 16,
    "bike": 3
}


def get_coordinates(location):
    """Find the coordinates of a city using Photon."""

    response = requests.get(
        "https://photon.komoot.io/api/",
        params={"q": location, "limit": 10, "lang": "en"},
        headers={"User-Agent": "TripMateAI/1.0"},
        timeout=30
    )

    response.raise_for_status()

    features = response.json().get("features", [])

    for feature in features:
        properties = feature.get("properties", {})

        if properties.get("osm_value") in ["city", "town"]:
            coordinates = feature["geometry"]["coordinates"]

            return {
                "latitude": coordinates[1],
                "longitude": coordinates[0]
            }

    raise ValueError(f"Could not locate {location}")


def get_road_distance(origin, destination):
    """Calculate road distance between two locations."""

    start = get_coordinates(origin)
    end = get_coordinates(destination)

    coordinates = (
        f"{start['longitude']},{start['latitude']};"
        f"{end['longitude']},{end['latitude']}"
    )

    response = requests.get(
        f"{OSRM_URL}/{coordinates}",
        params={"overview": "false"},
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("Could not calculate road distance.")

    route = data["routes"][0]

    return {
        "distance_km": round(route["distance"] / 1000, 2),
        "duration_minutes": round(route["duration"] / 60, 2)
    }


def estimate_transport_cost(origin, destination, mode, travellers=1):
    """
    Estimate one-way and return transport cost.

    Car, cab and bike estimates use illustrative per-km rates.
    Bus, train and flight require separate fare data.
    """

    mode = mode.lower()

    if travellers < 1:
        raise ValueError("Travellers must be at least one.")

    if mode in ["car", "cab", "bike"]:

        route = get_road_distance(origin, destination)

        one_way_cost = (
            route["distance_km"] * COST_PER_KM[mode]
        )

        total_cost = round(one_way_cost * 2)

        return {
            "mode": mode,
            "distance_one_way_km": route["distance_km"],
            "duration_one_way_minutes": route["duration_minutes"],
            "one_way_estimated_cost": round(one_way_cost),
            "round_trip_estimated_cost": total_cost,
            "travellers": travellers,
            "fare_type": "Illustrative vehicle cost estimate"
        }

    return {
        "mode": mode,
        "status": "fare_data_required",
        "message": (
            f"Live or route-specific {mode} fare data "
            "is not connected yet. No fare has been invented."
        )
    }


if __name__ == "__main__":

    result = estimate_transport_cost(
        origin="Delhi",
        destination="Jaipur",
        mode="car",
        travellers=2
    )

    print("\nTRANSPORT ESTIMATE")
    print("------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
